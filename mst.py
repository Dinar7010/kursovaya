import heapq

def prim(n, adj):
    visited = [False] * n
    visited[0] = True
    heap = list(adj[0])
    heapq.heapify(heap)
    total, taken = 0, 0
    while heap and taken < n - 1:
        w, v = heapq.heappop(heap)
        if visited[v]:
            continue
        visited[v] = True
        total += w
        taken += 1
        for e in adj[v]:
            if not visited[e[1]]:
                heapq.heappush(heap, e)
    return total

def kruskal(n, edges):
    parent = list(range(n))
    rank = [0] * n
    total, taken = 0, 0
    for w, u, v in sorted(edges):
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
    return total