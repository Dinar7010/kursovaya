"""Алгоритмы построения минимального остовного дерева (МОД): Прим и Краскал.

Представление графа:
  * для Краскала  - список рёбер [(w, u, v), ...];
  * для Прима     - списки смежности adj[u] = [(w, v), ...].
Обе структуры строятся ДО замеров времени (см. benchmark.py).
"""
import heapq


# --------------------------------------------------------------------------- #
#                                   ПРИМ                                      #
# --------------------------------------------------------------------------- #
def prim(n, adj):
    """Алгоритм Прима на бинарной куче (heapq). Возвращает вес МОД."""
    visited = [False] * n
    visited[0] = True
    heap = list(adj[0])                 # рёбра, исходящие из стартовой вершины
    heapq.heapify(heap)
    total, taken = 0, 0
    while heap and taken < n - 1:
        w, v = heapq.heappop(heap)      # самое лёгкое ребро на границе
        if visited[v]:                  # "ленивое" удаление устаревших рёбер
            continue
        visited[v] = True
        total += w
        taken += 1
        for e in adj[v]:
            if not visited[e[1]]:
                heapq.heappush(heap, e)
    return total


# --------------------------------------------------------------------------- #
#                                  КРАСКАЛ                                    #
# --------------------------------------------------------------------------- #
def kruskal(n, edges):
    """Алгоритм Краскала + система непересекающихся множеств (DSU).
    Возвращает вес МОД."""
    parent = list(range(n))
    rank = [0] * n
    total, taken = 0, 0
    for w, u, v in sorted(edges):       # сортировка рёбер по весу
        # find с сжатием путей (метод "половинного пути")
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        if u == v:                      # ребро замыкает цикл - пропускаем
            continue
        if rank[u] < rank[v]:           # union по рангу
            u, v = v, u
        parent[v] = u
        if rank[u] == rank[v]:
            rank[u] += 1
        total += w
        taken += 1
        if taken == n - 1:              # досрочный выход: остов построен
            break
    return total


# --------------------------------------------------------------------------- #
#          Версии со счётчиками операций (используются для анализа)           #
# --------------------------------------------------------------------------- #
def prim_counted(n, adj):
    """Возвращает (вес, число push, число pop) для кучи Прима."""
    visited = [False] * n
    visited[0] = True
    heap = list(adj[0])
    heapq.heapify(heap)
    pushes, pops = len(heap), 0
    total, taken = 0, 0
    while heap and taken < n - 1:
        w, v = heapq.heappop(heap)
        pops += 1
        if visited[v]:
            continue
        visited[v] = True
        total += w
        taken += 1
        for e in adj[v]:
            if not visited[e[1]]:
                heapq.heappush(heap, e)
                pushes += 1
    return total, pushes, pops


def kruskal_counted(n, edges):
    """Возвращает (вес, число просмотренных рёбер до досрочного выхода)."""
    parent = list(range(n))
    rank = [0] * n
    total, taken, seen = 0, 0, 0
    for w, u, v in sorted(edges):
        seen += 1
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        if u == v:
            continue
        if rank[u] < rank[v]:
            u, v = v, u
        parent[v] = u
        if rank[u] == rank[v]:
            rank[u] += 1
        total += w
        taken += 1
        if taken == n - 1:
            break
    return total, seen