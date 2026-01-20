#!/usr/bin/env python3
"""
Generate random chordal graphs in different size ranges.
Creates 4 files with 10 random chordal graphs each in different vertex ranges.
"""

import os
import random


def generate_random_chordal_graph(n):
    """
    Generate a random chordal graph with n vertices.
    Uses the method: start with a clique, then add vertices that connect to 
    existing cliques.
    """
    if n == 0:
        return []
    
    edges = []
    
    # Start with a small random clique (1 to min(3, n) vertices)
    initial_clique_size = random.randint(1, min(3, n))
    
    # Create initial clique
    for u in range(initial_clique_size):
        for v in range(u + 1, initial_clique_size):
            edges.append((u, v))
    
    # Add remaining vertices one by one
    for new_vertex in range(initial_clique_size, n):
        # Pick a random subset of existing vertices to form a clique with
        # (this ensures the chordal property)
        num_existing = new_vertex
        
        if num_existing > 0:
            # Choose how many vertices to connect to (at least 1, at most all)
            num_connections = random.randint(1, min(num_existing, 5))
            
            # Pick random vertices to connect to
            vertices_to_connect = random.sample(range(num_existing), num_connections)
            
            # Connect new vertex to chosen vertices (forms a clique with them)
            for v in vertices_to_connect:
                edges.append((min(new_vertex, v), max(new_vertex, v)))
            
            # Ensure the chosen vertices form a clique among themselves
            for i in range(len(vertices_to_connect)):
                for j in range(i + 1, len(vertices_to_connect)):
                    u = vertices_to_connect[i]
                    v = vertices_to_connect[j]
                    edge = (min(u, v), max(u, v))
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
    """Generate a test file with random chordal graphs"""
    print(f"Generating {filename}...")
    print(f"  {num_graphs} chordal graphs with vertices in range [{min_vertices}, {max_vertices}]")
    
    with open(filename, 'w') as f:
        for i in range(num_graphs):
            n = random.randint(min_vertices, max_vertices)
            edges = generate_random_chordal_graph(n)
            write_graph(f, n, edges)
            
            print(f"    Graph {i+1}: {n} vertices, {len(edges)} edges")
    
    print(f"  Saved to: {filename}")
    print()


def main():
    output_dir = "tests"
    os.makedirs(output_dir, exist_ok=True)
    
    random.seed(42)  # For reproducibility
    
    print("=" * 60)
    print("GENERATING RANDOM CHORDAL GRAPH TEST FILES")
    print("=" * 60)
    print()
    
    # Generate test files
    generate_test_file(
        os.path.join(output_dir, "chord_tests_1_9.in"),
        num_graphs=10,
        min_vertices=1,
        max_vertices=9
    )
    
    generate_test_file(
        os.path.join(output_dir, "chord_tests_10_199.in"),
        num_graphs=10,
        min_vertices=10,
        max_vertices=199
    )
    
    generate_test_file(
        os.path.join(output_dir, "chord_tests_200_499.in"),
        num_graphs=10,
        min_vertices=200,
        max_vertices=499
    )
    
    generate_test_file(
        os.path.join(output_dir, "chord_tests_500_999.in"),
        num_graphs=10,
        min_vertices=500,
        max_vertices=999
    )
    
    print("=" * 60)
    print("ALL CHORDAL TEST FILES GENERATED!")
    print("=" * 60)


if __name__ == "__main__":
    main()