import gc
import random
import time

from mst import prim, kruskal

random.seed(1)
gc.disable()
GRAPHS = 100


def make_graph(n, m):
    pairs = [(random.randrange(v), v) for v in range(1, n)]
    used = set(pairs)
    others = [(a, b) for a in range(n) for b in range(a + 1, n) if (a, b) not in used]
    pairs += random.sample(others, m - (n - 1))
    edges = []
    adj = [[] for _ in range(n)]
    for a, b in pairs:
        w = random.randint(1, 1000000)
        edges.append((w, a, b))
        adj[a].append((w, b))
        adj[b].append((w, a))
    return edges, adj


def run_case(n, m):
    prim_time = 0
    kruskal_time = 0
    for _ in range(GRAPHS):
        edges, adj = make_graph(n, m)

        start = time.perf_counter()
        w1 = prim(n, adj)
        prim_time += time.perf_counter() - start

        start = time.perf_counter()
        w2 = kruskal(n, edges)
        kruskal_time += time.perf_counter() - start

        assert w1 == w2, "веса остовных деревьев не совпали!"
    return prim_time / GRAPHS * 1000, kruskal_time / GRAPHS * 1000

cases = []
for n in [10, 20, 50, 100, 200, 500, 1000]:
    cases.append(("sparse", n, 3 * n))
for n in [10, 20, 50, 100, 200, 500, 1000]:
    cases.append(("dense", n, n * (n - 1) // 4))
for m in [600, 1500, 3000, 6000, 12000, 22500, 44850]:
    cases.append(("sweep", 300, m))

with open("results.csv", "w", encoding="utf-8") as f:
    f.write("series,V,E,prim_ms,kruskal_ms\n")
    print(f"{'серия':8}{'V':>6}{'E':>8}{'Прим, мс':>12}{'Краскал, мс':>14}{'К / П':>8}")
    for series, n, m in cases:
        t_prim, t_kruskal = run_case(n, m)
        f.write(f"{series},{n},{m},{t_prim:.4f},{t_kruskal:.4f}\n")
        print(f"{series:8}{n:6}{m:8}{t_prim:12.3f}{t_kruskal:14.3f}{t_kruskal / t_prim:8.2f}", flush=True)

print("результаты в results.csv")