#!/usr/bin/env python3
"""
Generate Kneser graphs.
Kneser graph K(n,k) has:
- Vertices: all k-element subsets of {1,2,...,n}
- Edges: two vertices are connected if their sets are disjoint
- Chromatic number: n - 2k + 2 (proven by Lovász)

Examples:
K(5,2) = Petersen graph (10 vertices, χ = 3)
K(6,2) = 15 vertices, χ = 4
K(7,3) = 35 vertices, χ = 3
"""

import os
from itertools import combinations


def generate_kneser_graph(n, k):
    """
    Generate Kneser graph K(n,k).
    
    Vertices: all k-element subsets of {0,1,...,n-1}
    Edges: connect two vertices if their sets are disjoint
    """
    # Generate all k-element subsets
    vertices = list(combinations(range(n), k))
    num_vertices = len(vertices)
    
    # Map subset to vertex index
    vertex_to_idx = {v: i for i, v in enumerate(vertices)}
    
    edges = []
    
    # Two vertices are adjacent if their sets are disjoint
    for i in range(num_vertices):
        for j in range(i + 1, num_vertices):
            set_i = set(vertices[i])
            set_j = set(vertices[j])
            
            # Check if sets are disjoint
            if set_i.isdisjoint(set_j):
                edges.append((i, j))
    
    return num_vertices, edges


def chromatic_number_kneser(n, k):
    """
    Chromatic number of K(n,k) is n - 2k + 2
    (Lovász's theorem)
    """
    if 2 * k > n:
        return 0  # Graph is empty
    return n - 2 * k + 2


def write_graph(f, n, edges):
    """Write a single graph to file"""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    
    for neighbors in adj:
        neighbors.sort()
    
    f.write(f"{n}\n")
    for neighbors in adj:
        f.write(" ".join(map(str, neighbors)) + "\n")


def main():
    output_dir = "tests"
    os.makedirs(output_dir, exist_ok=True)
    
    print("=" * 60)
    print("GENERATING KNESER GRAPHS")
    print("=" * 60)
    print()
    print("K(n,k) has chromatic number = n - 2k + 2")
    print()
    
    # Generate interesting Kneser graphs
    kneser_configs = [
        (5, 2),   # Petersen graph - famous! 10 vertices, χ = 3
        (6, 2),   # 15 vertices, χ = 4
        (7, 2),   # 21 vertices, χ = 5
        (8, 2),   # 28 vertices, χ = 6
        (7, 3),   # 35 vertices, χ = 3
        (8, 3),   # 56 vertices, χ = 4
        (9, 3),   # 84 vertices, χ = 5
        (9, 4),   # 126 vertices, χ = 3
        (10, 4),  # 210 vertices, χ = 4
        (11, 4),  # 330 vertices, χ = 5
        (11, 5),  # 462 vertices, χ = 3
    ]
    
    output_file = os.path.join(output_dir, "kneser_tests.in")
    
    with open(output_file, 'w') as f:
        for n, k in kneser_configs:
            print(f"Generating K({n},{k})...", end=' ')
            
            num_vertices, edges = generate_kneser_graph(n, k)
            chromatic = chromatic_number_kneser(n, k)
            
            write_graph(f, num_vertices, edges)
            
            print(f"{num_vertices} vertices, {len(edges)} edges, χ = {chromatic}")
    
    print()
    print(f"Generated {len(kneser_configs)} Kneser graphs")
    print(f"Saved to: {output_file}")
    print()
    print("Notable graphs:")
    print("  K(5,2) = Petersen graph (10 vertices, χ = 3)")
    print("  K(n,2) = generalized Petersen graphs")


if __name__ == "__main__":
    main()