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
import math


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
    
    # Algorithmically generate up to 50 Kneser graph configs
    # We vary n and k and keep only those with binomial(n,k) <= max_vertices
    max_configs = 50
    max_vertices = 1000

    def generate_kneser_configs(max_configs=50, max_vertices=1000, n_start=5, n_max=80):
        configs = []
        for n in range(n_start, n_max + 1):
            # only consider 1 <= k <= n//2 (K(n,k) and K(n,n-k) are isomorphic)
            for k in range(1, n // 2 + 1):
                try:
                    num_vertices = math.comb(n, k)
                except AttributeError:
                    # Fallback if comb not available (very old Python)
                    from math import factorial
                    num_vertices = factorial(n) // (factorial(k) * factorial(n - k))

                # Skip trivial/empty graphs and those that exceed max size
                if num_vertices < 2 or num_vertices > max_vertices:
                    continue

                configs.append((n, k, num_vertices))

                if len(configs) >= max_configs:
                    break
            if len(configs) >= max_configs:
                break

        # Sort by number of vertices (ascending), then by n, then k for determinism
        configs.sort(key=lambda t: (t[2], t[0], t[1]))
        # Return only (n,k) pairs
        return [(n, k) for n, k, _ in configs]

    kneser_configs = generate_kneser_configs(max_configs=max_configs, max_vertices=max_vertices)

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