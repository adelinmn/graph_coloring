#!/usr/bin/env python3
"""
Generate complete graphs in different size ranges.
Creates 4 files with 10 complete graphs each in different vertex ranges.
Complete graphs K_n require n colors (worst case for coloring).
"""

import os
import random


def generate_complete_graph(n):
    """
    Generate a complete graph with n vertices.
    Every vertex is connected to every other vertex.
    """
    edges = []
    
    for u in range(n):
        for v in range(u + 1, n):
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
    """Generate a test file with complete graphs"""
    print(f"Generating {filename}...")
    print(f"  {num_graphs} complete graphs with vertices in range [{min_vertices}, {max_vertices}]")
    
    with open(filename, 'w') as f:
        for i in range(num_graphs):
            n = random.randint(min_vertices, max_vertices)
            edges = generate_complete_graph(n)
            write_graph(f, n, edges)
            
            print(f"    Graph {i+1}: K_{n} with {n} vertices, {len(edges)} edges")
    
    print(f"  Saved to: {filename}")
    print()


def main():
    output_dir = "tests"
    os.makedirs(output_dir, exist_ok=True)
    
    random.seed(42)  # For reproducibility
    
    print("=" * 60)
    print("GENERATING COMPLETE GRAPH TEST FILES")
    print("=" * 60)
    print()
    
    # Generate test files
    generate_test_file(
        os.path.join(output_dir, "complete_tests_1_9.in"),
        num_graphs=10,
        min_vertices=1,
        max_vertices=9
    )
    
    # For larger complete graphs, limit the size as they become very dense
    generate_test_file(
        os.path.join(output_dir, "complete_tests_10_99.in"),
        num_graphs=10,
        min_vertices=10,
        max_vertices=99
    )
    
    generate_test_file(
        os.path.join(output_dir, "complete_tests_100_199.in"),
        num_graphs=10,
        min_vertices=100,
        max_vertices=199
    )
    
    generate_test_file(
        os.path.join(output_dir, "complete_tests_200_499.in"),
        num_graphs=10,
        min_vertices=200,
        max_vertices=499
    )
    
    print("=" * 60)
    print("ALL COMPLETE TEST FILES GENERATED!")
    print("=" * 60)


if __name__ == "__main__":
    main()