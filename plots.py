import matplotlib.pyplot as plt

rows = []
with open("results.csv", encoding="utf-8") as f:
    next(f)
    for line in f:
        series, n, m, t_prim, t_kruskal = line.strip().split(",")
        rows.append((series, int(n), int(m), float(t_prim), float(t_kruskal)))


def draw(series, x_index, x_label, title, file_name):
    data = [r for r in rows if r[0] == series]
    x = [r[x_index] for r in data]
    plt.figure(figsize=(6.6, 4))
    plt.plot(x, [r[3] for r in data], "o-", label="Прим")
    plt.plot(x, [r[4] for r in data], "s-", label="Краскал")
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel(x_label)
    plt.ylabel("Среднее время, мс")
    plt.title(title)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.savefig(file_name, dpi=200, bbox_inches="tight")
    plt.close()

draw("sparse", 1, "Число вершин V", "Разреженные графы (E = 3V)", "fig1_sparse.png")
draw("dense", 1, "Число вершин V", "Плотные графы (E = V(V-1)/4)", "fig2_dense.png")
draw("sweep", 2, "Число рёбер E (V = 300)", "Влияние числа рёбер при V = 300", "fig3_sweep.png")
print("Графики сохранены: fig1_sparse.png, fig2_dense.png, fig3_sweep.png")