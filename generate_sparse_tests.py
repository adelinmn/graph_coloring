#!/usr/bin/env python3
"""
Generate random sparse graphs in different size ranges.
Creates 4 files with 10 random sparse graphs each in different vertex ranges.
Sparse means low edge density (around 5-10% of possible edges).
"""

import os
import random


def generate_random_sparse_graph(n):
    """
    Generate a random sparse graph with n vertices.
    Uses low edge probability to create sparse structure.
    """
    edges = []
    
    # For sparse graphs, use very low edge probability
    if n < 10:
        edge_prob = 0.15
    elif n < 100:
        edge_prob = 0.08
    elif n < 500:
        edge_prob = 0.03
    else:
        edge_prob = 0.01
    
    for u in range(n):
        for v in range(u + 1, n):
            if random.random() < edge_prob:
                edges.append((u, v))
    
    # Ensure connectivity by adding a spanning tree if graph is disconnected
    # Check basic connectivity
    if n > 1 and len(edges) < n - 1:
        # Add minimum edges to make it connected (form a path)
        for i in range(n - 1):
            edge = (i, i + 1)
            if edge not in edges:
                edges.append(edge)
    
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
    """Generate a test file with random sparse graphs"""
    print(f"Generating {filename}...")
    print(f"  {num_graphs} sparse graphs with vertices in range [{min_vertices}, {max_vertices}]")
    
    with open(filename, 'w') as f:
        for i in range(num_graphs):
            n = random.randint(min_vertices, max_vertices)
            edges = generate_random_sparse_graph(n)
            write_graph(f, n, edges)
            
            print(f"    Graph {i+1}: {n} vertices, {len(edges)} edges")
    
    print(f"  Saved to: {filename}")
    print()


def main():
    output_dir = "tests"
    os.makedirs(output_dir, exist_ok=True)
    
    random.seed(42)  # For reproducibility
    
    print("=" * 60)
    print("GENERATING RANDOM SPARSE GRAPH TEST FILES")
    print("=" * 60)
    print()
    
    # Generate test files
    generate_test_file(
        os.path.join(output_dir, "sparse_tests_1_9.in"),
        num_graphs=10,
        min_vertices=1,
        max_vertices=9
    )
    
    generate_test_file(
        os.path.join(output_dir, "sparse_tests_10_199.in"),
        num_graphs=10,
        min_vertices=10,
        max_vertices=199
    )
    
    generate_test_file(
        os.path.join(output_dir, "sparse_tests_200_499.in"),
        num_graphs=10,
        min_vertices=200,
        max_vertices=499
    )
    
    generate_test_file(
        os.path.join(output_dir, "sparse_tests_500_999.in"),
        num_graphs=10,
        min_vertices=500,
        max_vertices=999
    )
    
    print("=" * 60)
    print("ALL SPARSE TEST FILES GENERATED!")
    print("=" * 60)


if __name__ == "__main__":
    main()