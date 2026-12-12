import gc
import json
import platform
import sys
import time

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import minimum_spanning_tree

import importlib.util
import os

_MST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mst.py")
if not os.path.exists(_MST):
    sys.exit("Рядом с benchmark.py должен лежать файл mst.py: " + _MST)
_spec = importlib.util.spec_from_file_location("mst_local", _MST)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
prim, kruskal = _mod.prim, _mod.kruskal
prim_counted, kruskal_counted = _mod.prim_counted, _mod.kruskal_counted

_pair_cache = {}


def all_pairs(n):
    if n not in _pair_cache:
        a, b = np.triu_indices(n, k=1)
        _pair_cache[n] = a.astype(np.int64) * n + b
    return _pair_cache[n]


def gen_graph(n, m, rng):
    perm = rng.permutation(n)
    idx = (rng.random(n - 1) * np.arange(1, n)).astype(np.int64)
    tu, tv = perm[1:], perm[idx]
    tree_ids = np.minimum(tu, tv).astype(np.int64) * n + np.maximum(tu, tv)
    pairs = all_pairs(n)
    extra_cnt = m - (n - 1)
    if extra_cnt > 0:
        cand = pairs[~np.isin(pairs, tree_ids)]
        extra = rng.choice(cand, size=extra_cnt, replace=False)
        ids = np.concatenate([tree_ids, extra])
    else:
        ids = tree_ids
    u, v = ids // n, ids % n
    w = rng.integers(1, 1_000_001, size=len(ids))
    return u, v, w


def build_structures(n, u, v, w):
    ul, vl, wl = u.tolist(), v.tolist(), w.tolist()
    edges = list(zip(wl, ul, vl))
    adj = [[] for _ in range(n)]
    for wi, a, b in edges:
        adj[a].append((wi, b))
        adj[b].append((wi, a))
    csr = csr_matrix((w.astype(np.float64), (u, v)), shape=(n, n))
    return edges, adj, csr


def timed(func, *args):
    gc.disable()
    t0 = time.perf_counter()
    res = func(*args)
    t1 = time.perf_counter()
    gc.enable()
    return res, t1 - t0


def run_case(n, m, count, seed):
    rng = np.random.default_rng(seed)
    tp, tk, ts = [], [], []
    cnt_push, cnt_pop, cnt_seen = [], [], []
    for i in range(count):
        u, v, w = gen_graph(n, m, rng)
        edges, adj, csr = build_structures(n, u, v, w)
        rp, t1 = timed(prim, n, adj)
        rk, t2 = timed(kruskal, n, edges)
        rs, t3 = timed(minimum_spanning_tree, csr)
        rs = int(round(rs.sum()))
        assert rp == rk == rs, f"веса МОД не совпали: {rp} {rk} {rs}"
        tp.append(t1); tk.append(t2); ts.append(t3)
        if i < 20:
            _, pu, po = prim_counted(n, adj)
            _, seen = kruskal_counted(n, edges)
            cnt_push.append(pu); cnt_pop.append(po); cnt_seen.append(seen)
    f = lambda a: float(np.mean(a))
    s = lambda a: float(np.std(a))
    return dict(n=n, m=m, count=count,
                prim=f(tp), prim_std=s(tp), kruskal=f(tk), kruskal_std=s(tk),
                scipy=f(ts), prim_push=f(cnt_push), prim_pop=f(cnt_pop),
                kruskal_seen=f(cnt_seen))


SIZES = [10, 20, 50, 100, 200, 500, 1000]
COUNTS = {10: 1000, 20: 1000, 50: 1000, 100: 1000, 200: 300, 500: 100, 1000: 100}
SWEEP_N = 300
SWEEP_M = [600, 1500, 3000, 6000, 12000, 22500, 44850]


OUT_FILE = "results_local.json"


def hw_info():
    import ctypes
    cpu, ram = None, None
    try:
        if sys.platform.startswith("win"):
            import winreg
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()

            class MS(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("ml", ctypes.c_ulong),
                            ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong),
                            ("tpf", ctypes.c_ulonglong), ("apf", ctypes.c_ulonglong),
                            ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong),
                            ("ae", ctypes.c_ulonglong)]
            s = MS(); s.l = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
            ram = round(s.tp / 1024 ** 3, 1)
        elif sys.platform == "darwin":
            import subprocess
            cpu = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
            ram = round(int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True)) / 1024 ** 3, 1)
        else:
            for ln in open("/proc/cpuinfo", encoding="utf-8"):
                if ln.startswith("model name"):
                    cpu = ln.split(":", 1)[1].strip(); break
            for ln in open("/proc/meminfo", encoding="utf-8"):
                if ln.startswith("MemTotal"):
                    ram = round(int(ln.split()[1]) / 1024 ** 2, 1); break
    except Exception:
        pass
    return cpu or platform.processor(), ram


def main():
    import scipy
    if os.path.exists(OUT_FILE):
        with open(OUT_FILE, encoding="utf-8") as fh:
            out = json.load(fh)
    else:
        cpu, ram = hw_info()
        out = {"env": dict(python=sys.version.split()[0], platform=platform.platform(),
                           numpy=np.__version__, scipy=scipy.__version__,
                           cpu=cpu, cores=os.cpu_count(), ram_gb=ram),
               "sparse": [], "dense": [], "sweep": []}
        print("Оборудование:", out["env"], flush=True)

    def save():
        with open(OUT_FILE, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)

    def done(key, n, m):
        return any(r["n"] == n and r["m"] == m for r in out[key])

    for n in SIZES:
        m = min(3 * n, n * (n - 1) // 2)
        if not done("sparse", n, m):
            out["sparse"].append(run_case(n, m, COUNTS[n], seed=1000 + n))
            save(); print("sparse", n, m, flush=True)
    for n in SIZES:
        m = max(n * (n - 1) // 4, n - 1)
        if not done("dense", n, m):
            out["dense"].append(run_case(n, m, COUNTS[n], seed=2000 + n))
            save(); print("dense", n, m, flush=True)
    for m in SWEEP_M:
        if not done("sweep", SWEEP_N, m):
            out["sweep"].append(run_case(SWEEP_N, m, 100, seed=3000 + m))
            save(); print("sweep", SWEEP_N, m, flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()