#!/usr/bin/env python3
"""
Generate random graphs in different size ranges.
Creates 4 files with 10 random graphs each in different vertex ranges.
"""

import os
import random
import math


def generate_random_graph(n, edge_probability=0.3):
    """Generate an Erdős–Rényi random graph G(n,p)."""
    edges = []
    for u in range(n):
        for v in range(u + 1, n):
            if random.random() < edge_probability:
                edges.append((u, v))
    return edges


def degree_stats(n, edges):
    """Return (mu, sigma, cv) for degrees; cv is inf if mu==0 and n>1."""
    if n <= 0:
        return 0.0, 0.0, 0.0
    deg = [0] * n
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    mu = sum(deg) / n
    if mu == 0:
        return 0.0, 0.0, float('inf') if n > 1 else 0.0
    var = sum((d - mu) ** 2 for d in deg) / n
    sigma = math.sqrt(var)
    cv = sigma / mu
    return mu, sigma, cv


def choose_p_grid(n):
    """Choose p from a grid like in the referenced experimental setup."""
    # p in {0.05, 0.10, ..., 0.95}
    return random.choice([i / 100 for i in range(5, 100, 5)])


def generate_random_graph_cv_filtered(
    n,
    cv_target=0.25,
    cv_tolerance=0.06,
    max_attempts=300,
):
    """
    Generate G(n,p) then accept/reject based on degree CV.

    Acceptance rule:
      |CV - cv_target| <= cv_tolerance

    Falls back to the closest candidate if no sample matches within max_attempts.
    """
    best = None  # (abs_diff, p, edges, mu, sigma, cv)
    for _ in range(max_attempts):
        p = choose_p_grid(n)

        # For very small n, avoid p too small (often gives mu ~ 0 => CV ill-defined)
        if n < 10:
            p = max(p, 0.2)

        edges = generate_random_graph(n, p)
        mu, sigma, cv = degree_stats(n, edges)

        # cv may be inf if graph has no edges
        if math.isinf(cv):
            continue

        diff = abs(cv - cv_target)
        if best is None or diff < best[0]:
            best = (diff, p, edges, mu, sigma, cv)

        if diff <= cv_tolerance:
            return p, edges, mu, sigma, cv, True

    # Fallback: return the closest graph we saw (or an empty one if n<=1)
    if best is None:
        edges = []
        mu, sigma, cv = degree_stats(n, edges)
        return 0.0, edges, mu, sigma, cv, False
    _, p, edges, mu, sigma, cv = best
    return p, edges, mu, sigma, cv, False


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
    """Generate a test file with CV-filtered random graphs."""
    print(f"Generating {filename}...")
    print(f"  {num_graphs} graphs with vertices in range [{min_vertices}, {max_vertices}]")

    # Heuristic CV targets per bucket.
    # Rationale: for larger n, CV naturally shrinks for many p; keep a modest target.
    if max_vertices <= 9:
        cv_target, cv_tol = 0.30, 0.12
    elif max_vertices <= 199:
        cv_target, cv_tol = 0.25, 0.07
    elif max_vertices <= 499:
        cv_target, cv_tol = 0.22, 0.06
    else:
        cv_target, cv_tol = 0.20, 0.05
    
    with open(filename, 'w') as f:
        for i in range(num_graphs):
            n = random.randint(min_vertices, max_vertices)

            p, edges, mu, sigma, cv, accepted = generate_random_graph_cv_filtered(
                n,
                cv_target=cv_target,
                cv_tolerance=cv_tol,
                max_attempts=300,
            )
            write_graph(f, n, edges)

            status = "ok" if accepted else "best-effort"
            print(
                f"    Graph {i+1}: {n} vertices, {len(edges)} edges, "
                f"p={p:.2f}, CV={cv:.3f} ({status})"
            )
    
    print(f"  Saved to: {filename}")
    print()


def main():
    output_dir = "tests"
    os.makedirs(output_dir, exist_ok=True)
    
    random.seed(42)  # For reproducibility
    
    print("=" * 60)
    print("GENERATING RANDOM GRAPH TEST FILES")
    print("=" * 60)
    print()
    
    # Generate test files
    generate_test_file(
        os.path.join(output_dir, "raw_tests_1_9.in"),
        num_graphs=10,
        min_vertices=1,
        max_vertices=9
    )
    
    generate_test_file(
        os.path.join(output_dir, "raw_tests_10_199.in"),
        num_graphs=10,
        min_vertices=10,
        max_vertices=199
    )
    
    generate_test_file(
        os.path.join(output_dir, "raw_tests_200_499.in"),
        num_graphs=10,
        min_vertices=200,
        max_vertices=499
    )
    
    generate_test_file(
        os.path.join(output_dir, "raw_tests_500_999.in"),
        num_graphs=10,
        min_vertices=500,
        max_vertices=999
    )
    
    print("=" * 60)
    print("ALL TEST FILES GENERATED!")
    print("=" * 60)


if __name__ == "__main__":
    main()