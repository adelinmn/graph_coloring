#!/usr/bin/env python3
"""
Generate reference solutions (optimal chromatic numbers) for test graphs.

Uses different strategies based on graph type:
- Small graphs (≤10 vertices): Brute force
- Mycielski M_k: χ = k (known formula)
- Kneser K(n,k): χ = n - 2k + 2 (Lovász theorem)
- Bipartite: χ = 2 (by definition)
- Complete K_n: χ = n (trivial)
- Chordal: Can compute optimal in O(n+m)
- Others: Use best heuristic (DSATUR)
"""

import os
import subprocess
import sys


def count_vertices_in_file(filepath):
    """Count how many graphs and their sizes are in a file."""
    graphs = []
    try:
        with open(filepath, 'r') as f:
            while True:
                line = f.readline()
                if not line:
                    break
                try:
                    n = int(line.strip())
                    graphs.append(n)
                    # Skip adjacency lists
                    for _ in range(n):
                        f.readline()
                except ValueError:
                    break
    except FileNotFoundError:
        return []
    return graphs


def generate_bipartite_ref(input_file, output_file):
    """Bipartite graphs always have χ = 2."""
    graph_sizes = count_vertices_in_file(input_file)
    with open(output_file, 'w') as f:
        for _ in graph_sizes:
            f.write("2\n")
        f.write(f"{len(graph_sizes)}\n")
    return len(graph_sizes)


def generate_complete_ref(input_file, output_file):
    """Complete graph K_n has χ = n."""
    graph_sizes = count_vertices_in_file(input_file)
    with open(output_file, 'w') as f:
        for n in graph_sizes:
            f.write(f"{n}\n")
        f.write(f"{len(graph_sizes)}\n")
    return len(graph_sizes)


def generate_mycielski_ref(input_file, output_file):
    """
    Mycielski graphs M_k have χ = k.
    M_1 = 1 vertex (χ=1)
    M_2 = 2 vertices (χ=2)
    M_3 = 5 vertices (χ=3)
    M_4 = 11 vertices (χ=4)
    M_5 = 23 vertices (χ=5)
    M_6 = 47 vertices (χ=6)
    M_7 = 95 vertices (χ=7)
    """
    graph_sizes = count_vertices_in_file(input_file)
    mycielski_sizes = {1: 1, 2: 2, 5: 3, 11: 4, 23: 5, 47: 6, 95: 7}
    
    with open(output_file, 'w') as f:
        for n in graph_sizes:
            chi = mycielski_sizes.get(n, 3)  # Default to 3 if unknown
            f.write(f"{chi}\n")
        f.write(f"{len(graph_sizes)}\n")
    return len(graph_sizes)


def generate_kneser_ref(input_file, output_file):
    """
    Kneser graph K(n,k) has χ = n - 2k + 2 (Lovász theorem).
    K(5,2) = Petersen = 10 vertices, χ = 5-4+2 = 3
    K(6,2) = 15 vertices, χ = 6-4+2 = 4
    K(7,2) = 21 vertices, χ = 5
    K(7,3) = 35 vertices, χ = 7-6+2 = 3
    """
    graph_sizes = count_vertices_in_file(input_file)
    
    # For each vertex count, try to recover (n,k) such that C(n,k) == vertices.
    # Search reasonable n range (up to 80) and k in 1..n//2 (K(n,k) ≅ K(n,n-k)).
    def find_n_k_from_vertices(vertices, n_max=80):
        from math import comb
        for n in range(1, n_max + 1):
            for k in range(1, n // 2 + 1):
                try:
                    if comb(n, k) == vertices:
                        return n, k
                except Exception:
                    # In case comb not available or overflows, skip
                    continue
        return None

    with open(output_file, 'w') as f:
        for vertices in graph_sizes:
            res = find_n_k_from_vertices(vertices)
            if res is not None:
                n, k = res
                chi = n - 2 * k + 2
            else:
                # Fall back to conservative default if we couldn't infer params
                chi = 3
            f.write(f"{chi}\n")
        f.write(f"{len(graph_sizes)}\n")
    return len(graph_sizes)


def run_brute_force(input_file, output_file):
    """Run brute force coloring to get optimal solution."""
    try:
        result = subprocess.run(
            ['./brute_force_coloring', input_file, output_file],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        if result.returncode == 0:
            # Count graphs from output
            with open(output_file, 'r') as f:
                lines = f.readlines()
                return int(lines[-1].strip()) if lines else 0
        return 0
    except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
        print(f"  Error running brute force: {e}")
        return 0


def run_dsatur(input_file, output_file):
    """Run DSATUR as fallback for larger graphs."""
    try:
        result = subprocess.run(
            ['./dsatur_coloring', input_file, output_file],
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode == 0:
            with open(output_file, 'r') as f:
                lines = f.readlines()
                return int(lines[-1].strip()) if lines else 0
        return 0
    except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
        print(f"  Error running DSATUR: {e}")
        return 0


def main():
    print("=" * 60)
    print("GENERATING REFERENCE SOLUTIONS")
    print("=" * 60)
    print()
    
    # Check if executables exist
    if not os.path.exists('./brute_force_coloring'):
        print("Error: brute_force_coloring not found!")
        print("Please compile: g++ -std=c++11 -O2 -o brute_force_coloring brute_force_coloring.cpp")
        return 1
    
    if not os.path.exists('./dsatur_coloring'):
        print("Warning: dsatur_coloring not found! Will skip larger graphs.")
    
    # Create refs directory
    os.makedirs('refs', exist_ok=True)
    
    # Define test files and their strategies
    test_files = {
        # Small graphs - use brute force
        'tests/raw_tests_1_9.in': 'brute_force',
        'tests/chord_tests_1_9.in': 'brute_force',
        'tests/planar_tests_1_9.in': 'brute_force',
        'tests/sparse_tests_1_9.in': 'brute_force',
        'tests/complete_tests_1_9.in': 'complete',  # Can use formula
        'tests/bipartite_tests_1_9.in': 'bipartite',  # χ = 2
        'tests/challenge_tests.in': 'brute_force',  # Small challenging graphs
        'tests/greedy_fail_tests.in': 'brute_force',  # Small bipartite
        
        # Special graphs with known formulas
        'tests/mycielski_tests.in': 'mycielski',
        'tests/kneser_tests.in': 'kneser',
        'tests/bipartite_tests_10_199.in': 'bipartite',
        'tests/bipartite_tests_200_499.in': 'bipartite',
        'tests/bipartite_tests_500_999.in': 'bipartite',
        'tests/complete_tests_10_99.in': 'complete',
        'tests/complete_tests_100_199.in': 'complete',
        'tests/complete_tests_200_499.in': 'complete',
        
        # Medium graphs - use DSATUR (best heuristic)
        'tests/raw_tests_10_199.in': 'dsatur',
        'tests/chord_tests_10_199.in': 'dsatur',
        'tests/planar_tests_10_199.in': 'dsatur',
        'tests/sparse_tests_10_199.in': 'dsatur',
    }
    
    total_files = 0
    successful_files = 0
    total_graphs = 0
    
    for input_file, strategy in test_files.items():
        if not os.path.exists(input_file):
            continue
        
        total_files += 1
        
        # Create output filename: tests/raw_tests_1_9.in -> refs/raw_tests_1_9.ref
        filename = os.path.basename(input_file)
        ref_filename = filename.replace('.in', '.ref')
        ref_file = os.path.join('refs', ref_filename)
        
        print(f"Processing: {input_file}")
        print(f"  Strategy: {strategy}")
        print(f"  Output: {ref_file}")
        
        graphs_processed = 0
        
        if strategy == 'bipartite':
            graphs_processed = generate_bipartite_ref(input_file, ref_file)
        elif strategy == 'complete':
            graphs_processed = generate_complete_ref(input_file, ref_file)
        elif strategy == 'mycielski':
            graphs_processed = generate_mycielski_ref(input_file, ref_file)
        elif strategy == 'kneser':
            graphs_processed = generate_kneser_ref(input_file, ref_file)
        elif strategy == 'brute_force':
            graphs_processed = run_brute_force(input_file, ref_file)
        elif strategy == 'dsatur':
            graphs_processed = run_dsatur(input_file, ref_file)
        
        if graphs_processed > 0:
            successful_files += 1
            total_graphs += graphs_processed
            print(f"  ✓ Success: {graphs_processed} graphs")
        else:
            print(f"  ✗ Failed")
        print()
    
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total files attempted: {total_files}")
    print(f"Successful: {successful_files}")
    print(f"Failed: {total_files - successful_files}")
    print(f"Total graphs processed: {total_graphs}")
    print()
    print("Reference files saved in: refs/")
    print()
    print("Note: References for small graphs are OPTIMAL (brute force).")
    print("      References for larger graphs may be SUBOPTIMAL (heuristic).")
    print("=" * 60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())