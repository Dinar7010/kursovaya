"""Построение графиков по results_local.json (или results.json)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

import os
import sys

for f in ("Regular", "Bold", "Italic"):
    path = f"/usr/share/fonts/truetype/liberation/LiberationSerif-{f}.ttf"
    if os.path.exists(path):
        fm.fontManager.addfont(path)
plt.rcParams.update({"font.family": "serif",
                     "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
                     "font.size": 11, "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 100})

SRC = sys.argv[1] if len(sys.argv) > 1 else ("results_local.json" if os.path.exists("results_local.json") else "results.json")
R = json.load(open(SRC, encoding="utf-8"))
os.makedirs("figs", exist_ok=True)
C = {"prim": "#1f77b4", "kruskal": "#d62728", "scipy": "#2ca02c"}
L = {"prim": "Прим", "kruskal": "Краскал", "scipy": "SciPy (встроенная)"}
MK = {"prim": "o", "kruskal": "s", "scipy": "^"}


def size_plot(key, title, fname):
    d = R[key]
    x = [r["n"] for r in d]
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    for a in ("prim", "kruskal", "scipy"):
        ax.plot(x, [r[a] * 1e3 for r in d], marker=MK[a], color=C[a], label=L[a])
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Число вершин V"); ax.set_ylabel("Среднее время, мс")
    ax.set_title(title); ax.legend()
    fig.tight_layout(); fig.savefig(fname, dpi=300); plt.close(fig)


size_plot("sparse", "Разреженные графы (E = 3V)", "figs/fig1_sparse.png")
size_plot("dense", "Плотные графы (E = V(V-1)/4, плотность 50 %)", "figs/fig2_dense.png")

# --- зависимость от числа рёбер при V = 300 ---
d = R["sweep"]
m = [r["m"] for r in d]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.0, 3.8))
for a in ("prim", "kruskal", "scipy"):
    a1.plot(m, [r[a] * 1e3 for r in d], marker=MK[a], color=C[a], label=L[a])
a1.set_xscale("log"); a1.set_yscale("log")
a1.set_xlabel("Число рёбер E (V = 300)"); a1.set_ylabel("Среднее время, мс")
a1.set_title("Время работы"); a1.legend()
ratio = [r["kruskal"] / r["prim"] for r in d]
a2.plot(m, ratio, marker="D", color="#6a3d9a")
a2.axhline(1.0, color="k", lw=1, ls="--")
a2.set_xscale("log")
a2.set_xlabel("Число рёбер E (V = 300)"); a2.set_ylabel("Время Краскала / время Прима")
a2.set_title("Отношение времён (>1: Прим быстрее)")
fig.tight_layout(); fig.savefig("figs/fig3_sweep.png", dpi=300); plt.close(fig)

# --- групповая диаграмма при V = 500 ---
import numpy as np
sp = next(r for r in R["sparse"] if r["n"] == 500)
de = next(r for r in R["dense"] if r["n"] == 500)
fig, ax = plt.subplots(figsize=(6.6, 3.8))
w = 0.25
for i, a in enumerate(("prim", "kruskal", "scipy")):
    vals = [sp[a] * 1e3, de[a] * 1e3]
    bars = ax.bar(np.arange(2) + (i - 1) * w, vals, w, color=C[a], label=L[a])
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v * 1.06, f"{v:.2f}".replace(".", ","),
                ha="center", fontsize=9)
ax.set_yscale("log"); ax.set_ylim(0.15, 60)
ax.set_xticks(np.arange(2))
ax.set_xticklabels([f"Разреженный граф\n(V=500, E={sp['m']})",
                    f"Плотный граф\n(V=500, E={de['m']})"])
ax.set_ylabel("Среднее время, мс"); ax.legend(loc="upper left")
ax.set_title("Сравнение при V = 500")
fig.tight_layout(); fig.savefig("figs/fig4_bars.png", dpi=300); plt.close(fig)
print("figures ok")