#!/usr/bin/env python3
"""
Generate random bipartite graphs in different size ranges.
Creates 4 files with 10 random bipartite graphs each in different vertex ranges.
All bipartite graphs are 2-colorable.
"""

import os
import random


def generate_random_bipartite_graph(n):
    """
    Generate a random bipartite graph with n vertices.
    Splits vertices into two sets and only adds edges between sets.
    """
    edges = []
    
    if n <= 1:
        return edges
    
    # Split vertices into two sets
    split_point = random.randint(1, n - 1)
    set_A = list(range(split_point))
    set_B = list(range(split_point, n))
    
    # Add edges only between the two sets
    # Edge probability depends on graph size
    if n < 10:
        edge_prob = 0.5
    elif n < 100:
        edge_prob = 0.3
    elif n < 500:
        edge_prob = 0.15
    else:
        edge_prob = 0.08
    
    for u in set_A:
        for v in set_B:
            if random.random() < edge_prob:
                edges.append((u, v))
    
    return edges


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


def generate_test_file(filename, num_graphs, min_vertices, max_vertices):
    """Generate a test file with random bipartite graphs"""
    print(f"Generating {filename}...")
    print(f"  {num_graphs} bipartite graphs with vertices in range [{min_vertices}, {max_vertices}]")
    
    with open(filename, 'w') as f:
        for i in range(num_graphs):
            n = random.randint(min_vertices, max_vertices)
            edges = generate_random_bipartite_graph(n)
            write_graph(f, n, edges)
            
            print(f"    Graph {i+1}: {n} vertices, {len(edges)} edges")
    
    print(f"  Saved to: {filename}")
    print()


def main():
    output_dir = "tests"
    os.makedirs(output_dir, exist_ok=True)
    
    random.seed(42)  # For reproducibility
    
    print("=" * 60)
    print("GENERATING RANDOM BIPARTITE GRAPH TEST FILES")
    print("=" * 60)
    print()
    
    # Generate test files
    generate_test_file(
        os.path.join(output_dir, "bipartite_tests_1_9.in"),
        num_graphs=10,
        min_vertices=1,
        max_vertices=9
    )
    
    generate_test_file(
        os.path.join(output_dir, "bipartite_tests_10_199.in"),
        num_graphs=10,
        min_vertices=10,
        max_vertices=199
    )
    
    generate_test_file(
        os.path.join(output_dir, "bipartite_tests_200_499.in"),
        num_graphs=10,
        min_vertices=200,
        max_vertices=499
    )
    
    generate_test_file(
        os.path.join(output_dir, "bipartite_tests_500_999.in"),
        num_graphs=10,
        min_vertices=500,
        max_vertices=999
    )
    
    print("=" * 60)
    print("ALL BIPARTITE TEST FILES GENERATED!")
    print("=" * 60)


if __name__ == "__main__":
    main()