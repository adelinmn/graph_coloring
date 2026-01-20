#!/usr/bin/env python3
"""
Generate random planar graphs in different size ranges.
Creates 4 files with 10 random planar graphs each in different vertex ranges.
Uses incremental triangulation method for guaranteed planarity.
"""

import os
import random
import math


def generate_random_planar_graph(n):
    """
    Generate a random planar graph with n vertices.
    Uses incremental face subdivision starting from a triangle.
    Guarantees planarity.
    """
    if n == 0:
        return []
    if n == 1:
        return []
    if n == 2:
        return [(0, 1)]
    
    edges = set()
    
    # Start with a triangle
    edges.add((0, 1))
    edges.add((1, 2))
    edges.add((2, 0))
    
    # Track faces as triples of vertices
    faces = [(0, 1, 2)]
    
    # Add remaining vertices
    for new_vertex in range(3, n):
        if len(faces) == 0:
            # Fallback: just connect to a random existing vertex
            existing = random.randint(0, new_vertex - 1)
            edges.add((min(new_vertex, existing), max(new_vertex, existing)))
        else:
            # Pick a random face to subdivide
            face = random.choice(faces)
            faces.remove(face)
            
            v0, v1, v2 = face
            
            # Connect new vertex to all three vertices of the face
            edges.add((min(new_vertex, v0), max(new_vertex, v0)))
            edges.add((min(new_vertex, v1), max(new_vertex, v1)))
            edges.add((min(new_vertex, v2), max(new_vertex, v2)))
            
            # Create three new faces
            faces.append((new_vertex, v0, v1))
            faces.append((new_vertex, v1, v2))
            faces.append((new_vertex, v2, v0))
    
    # Optionally remove some edges to make it less dense (still planar)
    edges_list = list(edges)
    if len(edges_list) > n:
        # Remove up to 30% of edges randomly while keeping graph connected
        num_to_remove = random.randint(0, len(edges_list) // 3)
        
        for _ in range(num_to_remove):
            if len(edges_list) <= n - 1:  # Keep at least n-1 edges (tree)
                break
            
            # Try to remove a random edge
            edge_to_remove = random.choice(edges_list)
            edges_list.remove(edge_to_remove)
            
            # Check if graph is still connected (simple check)
            # If not, add it back
            if not is_connected(n, edges_list):
                edges_list.append(edge_to_remove)
    
    return edges_list


def is_connected(n, edges):
    """Check if graph is connected using DFS"""
    if n == 0:
        return True
    
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    
    visited = [False] * n
    stack = [0]
    visited[0] = True
    count = 1
    
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if not visited[v]:
                visited[v] = True
                count += 1
                stack.append(v)
    
    return count == n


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
    """Generate a test file with random planar graphs"""
    print(f"Generating {filename}...")
    print(f"  {num_graphs} planar graphs with vertices in range [{min_vertices}, {max_vertices}]")
    
    with open(filename, 'w') as f:
        for i in range(num_graphs):
            n = random.randint(min_vertices, max_vertices)
            edges = generate_random_planar_graph(n)
            write_graph(f, n, edges)
            
            print(f"    Graph {i+1}: {n} vertices, {len(edges)} edges")
    
    print(f"  Saved to: {filename}")
    print()


def main():
    output_dir = "tests"
    os.makedirs(output_dir, exist_ok=True)
    
    random.seed(42)  # For reproducibility
    
    print("=" * 60)
    print("GENERATING RANDOM PLANAR GRAPH TEST FILES")
    print("=" * 60)
    print()
    
    # Generate test files
    generate_test_file(
        os.path.join(output_dir, "planar_tests_1_9.in"),
        num_graphs=10,
        min_vertices=1,
        max_vertices=9
    )
    
    generate_test_file(
        os.path.join(output_dir, "planar_tests_10_199.in"),
        num_graphs=10,
        min_vertices=10,
        max_vertices=199
    )
    
    generate_test_file(
        os.path.join(output_dir, "planar_tests_200_499.in"),
        num_graphs=10,
        min_vertices=200,
        max_vertices=499
    )
    
    generate_test_file(
        os.path.join(output_dir, "planar_tests_500_999.in"),
        num_graphs=10,
        min_vertices=500,
        max_vertices=999
    )
    
    print("=" * 60)
    print("ALL PLANAR TEST FILES GENERATED!")
    print("=" * 60)


if __name__ == "__main__":
    main()