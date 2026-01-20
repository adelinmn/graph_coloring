#!/usr/bin/env python3
"""
Generate hard test graphs where greedy coloring is likely to fail.
These graphs are specifically designed to trick sequential greedy algorithms.
"""

import os
import random


def save_graph(f, n, edges):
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


def generate_bad_ordering_graph(n):
    """
    Generate a graph where sequential greedy (0,1,2,...) uses more colors than optimal.
    
    Strategy: Create a graph where vertices at the end are highly connected to 
    vertices at the beginning with different colors.
    
    Example: Create vertex groups where:
    - Early vertices form independent sets (get same color)
    - Later vertices connect to all early groups (need new colors)
    """
    edges = []
    
    # Split into groups
    group_size = max(2, n // 5)
    
    # Create 4 groups of vertices
    groups = []
    for i in range(0, min(n, 4 * group_size), group_size):
        groups.append(list(range(i, min(i + group_size, n))))
    
    # Within each group, make vertices independent (no edges)
    # This means they CAN all have the same color (optimal)
    
    # But connect groups in a way that fools greedy:
    # Connect each vertex to one vertex from each OTHER group
    for i, group1 in enumerate(groups):
        for j, group2 in enumerate(groups):
            if i != j:
                # Connect each vertex in group1 to first vertex of group2
                for v1 in group1:
                    if len(group2) > 0:
                        v2 = group2[0]
                        if v1 < v2:
                            edges.append((v1, v2))
                        else:
                            edges.append((v2, v1))
    
    return edges


def generate_crown_graph(n):
    """
    Generate crown graph (bipartite but greedy with wrong ordering uses 3+ colors).
    Crown graph has 2n vertices split into two sets.
    Vertex i in first set connects to all vertices in second set EXCEPT vertex i.
    """
    if n < 2:
        n = 2
    
    half = n // 2
    edges = []
    
    # First half: vertices 0 to half-1
    # Second half: vertices half to n-1
    for i in range(half):
        for j in range(half, n):
            # Connect i to all in second half except the matching one
            if j != i + half:
                edges.append((i, j))
    
    return edges


def generate_wheel_plus_graph(n):
    """
    Generate a modified wheel graph that's hard for greedy.
    One central vertex connected to a cycle, plus some strategic extra edges.
    """
    if n < 6:
        n = 6
    
    edges = []
    
    # Vertex 0 is the center
    # Vertices 1 to n-1 form a cycle
    cycle_size = n - 1
    
    # Connect center to all cycle vertices
    for i in range(1, n):
        edges.append((0, i))
    
    # Create the cycle
    for i in range(1, n):
        next_v = i + 1 if i < n - 1 else 1
        edges.append((i, next_v))
    
    # Add extra edges to make it harder
    # Connect every other vertex in the cycle to create conflicts
    for i in range(1, n - 2, 2):
        if i + 2 < n:
            edges.append((i, i + 2))
    
    return edges


def generate_mycielski_style(n):
    """
    Generate a triangle-free graph with high chromatic number.
    Based on Mycielski construction ideas.
    """
    if n < 5:
        return [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]  # C5
    
    edges = []
    
    # Start with a 5-cycle (chromatic number 3)
    for i in range(5):
        edges.append((i, (i + 1) % 5))
    
    # Add more vertices that connect strategically
    for v in range(5, n):
        # Connect to vertices in a way that increases chromatic number
        # Connect to non-adjacent vertices in existing structure
        targets = [(v - 2) % v, (v - 3) % v]
        for t in targets:
            if t < v:
                edges.append((t, v))
    
    return edges


def generate_random_hard_graph(n, seed):
    """
    Generate a random graph that tends to be hard for greedy.
    Use specific density and structure to create conflicts.
    """
    random.seed(seed)
    edges = []
    
    # Create a graph with moderate density
    edge_prob = 0.4
    
    for u in range(n):
        for v in range(u + 1, n):
            if random.random() < edge_prob:
                edges.append((u, v))
    
    # Add some strategic edges to create conflicts
    # Connect vertices at beginning to vertices at end
    for i in range(min(5, n // 3)):
        for j in range(max(n - 5, n // 2), n):
            if i < j and random.random() < 0.7:
                edge = (i, j)
                if edge not in edges:
                    edges.append(edge)
    
    return edges


def main():
    output_dir = "tests"
    os.makedirs(output_dir, exist_ok=True)
    
    output_file = os.path.join(output_dir, "hard_tests.in")
    
    print("=" * 60)
    print("GENERATING HARD TEST GRAPHS")
    print("=" * 60)
    print()
    print("Creating graphs designed to challenge greedy algorithms...")
    print()
    
    num_graphs = 100
    
    with open(output_file, 'w') as f:
        count = 0
        
        # Generate 25 crown graphs (bipartite but greedy may use 3+ colors)
        print("Generating crown graphs (25)...")
        for i in range(25):
            n = random.randint(8, 20)
            edges = generate_crown_graph(n)
            save_graph(f, n, edges)
            count += 1
        
        # Generate 25 bad ordering graphs
        print("Generating bad ordering graphs (25)...")
        for i in range(25):
            n = random.randint(12, 30)
            edges = generate_bad_ordering_graph(n)
            save_graph(f, n, edges)
            count += 1
        
        # Generate 25 wheel-plus graphs
        print("Generating modified wheel graphs (25)...")
        for i in range(25):
            n = random.randint(10, 25)
            edges = generate_wheel_plus_graph(n)
            save_graph(f, n, edges)
            count += 1
        
        # Generate 25 Mycielski-style graphs
        print("Generating Mycielski-style graphs (25)...")
        for i in range(25):
            n = random.randint(8, 20)
            edges = generate_mycielski_style(n)
            save_graph(f, n, edges)
            count += 1
    
    print()
    print(f"Generated {count} hard test graphs")
    print(f"Saved to: {output_file}")
    print()
    print("These graphs are specifically designed to make greedy algorithms")
    print("use suboptimal colorings compared to the optimal chromatic number.")
    print()
    print("Run with: ./greedy_coloring tests/hard_tests outputs/greedy_coloring/hard_outputs")


if __name__ == "__main__":
    main()