#!/usr/bin/env python3
"""
Generate Mycielski graphs.
Mycielski graphs are triangle-free but have arbitrarily high chromatic number.
This is a fascinating property for testing graph coloring algorithms.

M_1 = K_1 (single vertex), χ = 1
M_2 = K_2 (single edge), χ = 2  
M_3 = C_5 (5-cycle), χ = 3
M_4 = Grötzsch graph (11 vertices), χ = 4
M_5 = (23 vertices), χ = 5
...
M_k has chromatic number k and is triangle-free for k ≥ 3
"""

import os


def mycielski_construction(edges, n):
    """
    Apply Mycielski construction to a graph.
    Given graph G with n vertices and edges, constructs M(G).
    
    M(G) has 2n+1 vertices:
    - Original vertices: 0 to n-1
    - New vertices (copies): n to 2n-1  
    - One additional vertex: 2n
    
    Edges:
    - All original edges
    - For each edge (u,v) in G, add edges (u, v+n) and (v, u+n)
    - Connect vertex 2n to all new vertices (n to 2n-1)
    """
    new_edges = []
    
    # Keep all original edges
    for u, v in edges:
        new_edges.append((u, v))
    
    # For each edge (u,v), add edges to the copies
    for u, v in edges:
        # Add edge from u to copy of v
        new_edges.append((u, v + n))
        # Add edge from v to copy of u
        new_edges.append((v, u + n))
    
    # Connect the new vertex (2n) to all copy vertices (n to 2n-1)
    for i in range(n, 2 * n):
        new_edges.append((i, 2 * n))
    
    new_n = 2 * n + 1
    return new_edges, new_n


def generate_mycielski_sequence(max_iterations=6):
    """
    Generate sequence of Mycielski graphs M_1, M_2, M_3, ...
    
    M_1 = K_1 (1 vertex)
    M_2 = K_2 (2 vertices, 1 edge)
    M_3 = C_5 (5 vertices, 5 edges) - first interesting one
    M_4 = Grötzsch graph (11 vertices)
    ...
    """
    graphs = []
    
    # M_1: Single vertex (K_1)
    graphs.append((1, []))
    
    # M_2: Single edge (K_2)
    graphs.append((2, [(0, 1)]))
    
    # Generate M_3, M_4, M_5, ... by iterative construction
    current_n, current_edges = graphs[-1]
    
    for i in range(2, max_iterations):
        new_edges, new_n = mycielski_construction(current_edges, current_n)
        graphs.append((new_n, new_edges))
        current_n, current_edges = new_n, new_edges
        
        # Stop if graphs get too large
        if new_n > 1000:
            break
    
    return graphs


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
    print("GENERATING MYCIELSKI GRAPHS")
    print("=" * 60)
    print()
    print("Mycielski graphs are triangle-free with high chromatic number.")
    print("M_k has chromatic number k and is triangle-free for k ≥ 3")
    print()
    
    # Generate Mycielski sequence
    mycielski_graphs = generate_mycielski_sequence(max_iterations=7)
    
    # Write to file
    output_file = os.path.join(output_dir, "mycielski_tests.in")
    
    with open(output_file, 'w') as f:
        for i, (n, edges) in enumerate(mycielski_graphs, start=1):
            print(f"M_{i}: {n} vertices, {len(edges)} edges, χ = {i}")
            write_graph(f, n, edges)
    
    print()
    print(f"Generated {len(mycielski_graphs)} Mycielski graphs")
    print(f"Saved to: {output_file}")
    print()
    print("Graph details:")
    for i, (n, edges) in enumerate(mycielski_graphs, start=1):
        print(f"  M_{i}: {n} vertices, {len(edges)} edges, chromatic number = {i}")


if __name__ == "__main__":
    main()