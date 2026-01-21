import argparse
from typing import List, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


_NODE_BUCKETS: List[Tuple[int, int, str]] = [
    (1, 9, "1-9"),
    (10, 199, "10-199"),
    (200, 499, "200-499"),
    (500, 999, "500-999"),
]


def _kneser_baseline_chromatic(nodes: int, n_max: int = 80) -> Optional[int]:
    """Infer χ for a Kneser graph from vertex count.

    If the graph is K(n,k), then number of vertices is C(n,k) and the chromatic
    number is χ = n - 2k + 2.

    We try to recover (n,k) by searching for a match for C(n,k) == nodes.
    """
    if nodes is None or nodes < 2:
        return None

    import math

    for n in range(1, n_max + 1):
        for k in range(1, n // 2 + 1):
            if math.comb(n, k) == nodes:
                return n - 2 * k + 2
    return None


def _normalize(s: str) -> str:
    return (s or "").strip().lower().replace("-", "_")


def load_time_csv(path: str = "time.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    # Basic cleanup / types
    for col in ["method", "graph_type"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Coerce numeric columns if present
    for col in ["time_ms", "nodes", "edges", "chromatic"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def _select_series(df: pd.DataFrame, method: str, graph_type: str, metric: str) -> pd.DataFrame:
    """Return aggregated (nodes, metric) rows for a single (method, graph_type) selection."""
    if "method" not in df.columns or "graph_type" not in df.columns:
        raise ValueError("time.csv must contain 'method' and 'graph_type' columns")
    if "nodes" not in df.columns:
        raise ValueError("time.csv must contain a 'nodes' column")

    metric = metric.strip()
    if metric not in df.columns:
        raise ValueError(f"time.csv must contain '{metric}' column")

    m_norm = _normalize(method)
    gt_norm = _normalize(graph_type)

    df2 = df.copy()
    df2["_method_norm"] = df2["method"].astype(str).map(_normalize)
    df2["_gt_norm"] = df2["graph_type"].astype(str).map(_normalize)
    sub = df2[(df2["_method_norm"] == m_norm) & (df2["_gt_norm"] == gt_norm)].dropna(subset=["nodes", metric])

    if sub.empty:
        available_methods = sorted({m for m in df2["_method_norm"].unique() if m})
        available_types = sorted({t for t in df2["_gt_norm"].unique() if t})
        raise ValueError(
            "No rows match the requested method/graph_type. "
            f"Requested method='{method}', graph_type='{graph_type}'. "
            f"Available methods: {available_methods}. Available graph types: {available_types}."
        )

    agg = sub.groupby("nodes", as_index=False)[metric].mean().sort_values("nodes").reset_index(drop=True)
    # Standardize to a common column name for plotting
    return agg.rename(columns={metric: "value"})


def _series_mean_std(df: pd.DataFrame, method: str, graph_type: str, metric: str) -> Tuple[float, float, int]:
    """Return (mean, std, count) of the raw metric values for the given selection."""
    if "method" not in df.columns or "graph_type" not in df.columns:
        raise ValueError("time.csv must contain 'method' and 'graph_type' columns")
    if metric not in df.columns:
        raise ValueError(f"time.csv must contain '{metric}' column")

    m_norm = _normalize(method)
    gt_norm = _normalize(graph_type)

    df2 = df.copy()
    df2["_method_norm"] = df2["method"].astype(str).map(_normalize)
    df2["_gt_norm"] = df2["graph_type"].astype(str).map(_normalize)
    sub = df2[(df2["_method_norm"] == m_norm) & (df2["_gt_norm"] == gt_norm)].dropna(subset=[metric])
    if sub.empty:
        return float("nan"), float("nan"), 0

    values = sub[metric].astype(float).to_numpy()
    mean = float(np.mean(values))
    # sample stddev (ddof=1) when possible; otherwise 0.0
    std = float(np.std(values, ddof=1)) if len(values) >= 2 else 0.0
    return mean, std, int(len(values))


def _kneser_correctness(df: pd.DataFrame, method: str, graph_type: str, metric: str):
    """Compute correctness of reported chromatic numbers against Kneser baseline.

    Returns a dict with overall counts and per-bucket breakdown.
    Buckets follow the project's convention: 1-9, 10-199, 200-499, 500-999.
    """
    m_norm = _normalize(method)
    gt_norm = _normalize(graph_type)

    df2 = df.copy()
    df2["_method_norm"] = df2["method"].astype(str).map(_normalize)
    df2["_gt_norm"] = df2["graph_type"].astype(str).map(_normalize)
    sub = df2[(df2["_method_norm"] == m_norm) & (df2["_gt_norm"] == gt_norm)].dropna(subset=[metric, "nodes"])

    stats = {
        "total": 0,
        "correct": 0,
        "unknown_baseline": 0,
        "mismatches": 0,
        "per_bucket": {
            "1-9": {"total": 0, "correct": 0},
            "10-199": {"total": 0, "correct": 0},
            "200-499": {"total": 0, "correct": 0},
            "500-999": {"total": 0, "correct": 0},
        },
        "examples_mismatch": [],
    }

    for _, row in sub.iterrows():
        try:
            nodes = int(row["nodes"])
        except Exception:
            continue
        try:
            reported = float(row[metric])
        except Exception:
            continue

        baseline = _kneser_baseline_chromatic(nodes)
        stats["total"] += 1

        # Determine bucket
        if 1 <= nodes <= 9:
            bucket = "1-9"
        elif 10 <= nodes <= 199:
            bucket = "10-199"
        elif 200 <= nodes <= 499:
            bucket = "200-499"
        elif 500 <= nodes <= 999:
            bucket = "500-999"
        else:
            bucket = None

        if bucket:
            stats["per_bucket"][bucket]["total"] += 1

        if baseline is None:
            stats["unknown_baseline"] += 1
            # can't judge correctness
            continue

        # Compare using integer rounding for safety
        rep_int = int(round(reported))
        if rep_int == int(baseline):
            stats["correct"] += 1
            if bucket:
                stats["per_bucket"][bucket]["correct"] += 1
        else:
            stats["mismatches"] += 1
            stats["examples_mismatch"].append({"nodes": nodes, "reported": reported, "baseline": baseline})

    return stats


def _bucketed_series_mean_std(
    df: pd.DataFrame,
    method: str,
    graph_type: str,
    metric: str,
) -> List[Tuple[str, float, float, int]]:
    """Return per-node-bucket (bucket_label, mean, std, count) for the selection.

    Buckets follow the repo's test ranges: 1-9, 10-199, 200-499, 500-999.
    Std dev uses sample std (ddof=1) when n>=2.
    """
    if "method" not in df.columns or "graph_type" not in df.columns:
        raise ValueError("time.csv must contain 'method' and 'graph_type' columns")
    if "nodes" not in df.columns:
        raise ValueError("time.csv must contain a 'nodes' column")
    if metric not in df.columns:
        raise ValueError(f"time.csv must contain '{metric}' column")

    m_norm = _normalize(method)
    gt_norm = _normalize(graph_type)

    df2 = df.copy()
    df2["_method_norm"] = df2["method"].astype(str).map(_normalize)
    df2["_gt_norm"] = df2["graph_type"].astype(str).map(_normalize)
    sub = df2[(df2["_method_norm"] == m_norm) & (df2["_gt_norm"] == gt_norm)].dropna(subset=["nodes", metric])

    out: List[Tuple[str, float, float, int]] = []
    for lo, hi, label in _NODE_BUCKETS:
        b = sub[(sub["nodes"] >= lo) & (sub["nodes"] <= hi)][metric].astype(float).to_numpy()
        if b.size == 0:
            out.append((label, float("nan"), float("nan"), 0))
            continue
        mean = float(np.mean(b))
        std = float(np.std(b, ddof=1)) if b.size >= 2 else 0.0
        out.append((label, mean, std, int(b.size)))
    return out


def _print_bucketed_summary(df: pd.DataFrame, method: str, graph_type: str, metric: str) -> None:
    rows = _bucketed_series_mean_std(df, method, graph_type, metric=metric)
    print(f"{metric} summary ({method} / {graph_type})")
    for label, mean, std, n in rows:
        if n == 0 or np.isnan(mean):
            print(f"  nodes {label}: (no data)")
        else:
            print(f"  nodes {label}: mean = {mean:.3f} ± {std:.3f} (n={n})")
def plot_time_vs_nodes(
    df: pd.DataFrame,
    method: str,
    graph_type: str,
    out_path: Optional[str] = None,
    metric: str = "time_ms",
    logx: bool = False,
    logy: bool = False,
) -> str:
    # User-friendly matching (case/whitespace/underscores)
    m_norm = _normalize(method)
    gt_norm = _normalize(graph_type)

    agg = _select_series(df, method, graph_type, metric=metric)

    if out_path is None:
        out_path = f"{m_norm}_{gt_norm}_{metric}_vs_nodes.png"

    plt.figure(figsize=(10, 6))
    # Connected line (gives the "interpolated" look between points)
    plt.plot(agg["nodes"], agg["value"], marker="o", linewidth=1.5, alpha=0.85, label="mean per node")

    # Quadratic "interpolation" style curve (degree-2 polynomial fit)
    # Note: this is a fit (smooth curve), not guaranteed to pass through every point.
    if metric == "time_ms" and len(agg) >= 3:
        x = agg["nodes"].to_numpy(dtype=float)
        y = agg["value"].to_numpy(dtype=float)
        a, b, c = np.polyfit(x, y, 2)
        xq = np.linspace(x.min(), x.max(), 200)
        yq = a * xq**2 + b * xq + c
        plt.plot(xq, yq, linewidth=2.0, alpha=0.9, label="quadratic fit")

    # Perfect O(n^2) reference fit: y ≈ k * n^2 (scaled to best match the data)
    # Least-squares solution for k: k = (n^2 · y) / (n^2 · n^2)
    if metric == "time_ms" and len(agg) >= 2:
        n = agg["nodes"].to_numpy(dtype=float)
        y = agg["value"].to_numpy(dtype=float)
        n2 = n ** 2
        denom = float(np.dot(n2, n2))
        if denom > 0:
            k = float(np.dot(n2, y)) / denom
            y_n2 = k * n2
            plt.plot(agg["nodes"], y_n2, linestyle=":", linewidth=2.2, alpha=0.9, label=f"O(n^2) ref (k={k:.3g})")

    # Kneser baseline chromatic number (when plotting chromatic on kneser graphs)
    if metric == "chromatic" and gt_norm == "kneser" and len(agg) >= 1:
        baseline = [_kneser_baseline_chromatic(int(n)) for n in agg["nodes"].to_list()]
        if any(v is not None for v in baseline):
            # Replace missing values with NaN so matplotlib breaks the line
            yb = np.array([float(v) if v is not None else np.nan for v in baseline], dtype=float)
            plt.plot(agg["nodes"], yb, linestyle="--", linewidth=2.0, alpha=0.9, label="Kneser baseline χ")
    plt.xlabel("Number of Nodes")
    ylabel = "CPU Time (ms)" if metric == "time_ms" else metric
    plt.ylabel(ylabel)
    plt.title(f"{metric} vs Nodes — {method} on {graph_type}")

    # Optional log scaling
    if logx:
        plt.xscale("log")
    if logy:
        plt.yscale("log")

    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=160)
    plt.close()

    return out_path


def plot_compare_time_vs_nodes(
    df: pd.DataFrame,
    selections: List[Tuple[str, str]],
    out_path: str = "comparison_cpu_time_vs_nodes.png",
    show_quadratic: bool = False,
    show_n2: bool = False,
    metric: str = "time_ms",
    logx: bool = False,
    logy: bool = False,
) -> str:
    """Plot multiple (method, graph_type) series on the same axes for comparison."""
    plt.figure(figsize=(11, 7))

    for method, graph_type in selections:
        agg = _select_series(df, method, graph_type, metric=metric)
        label_base = f"{method} / {graph_type}"

        plt.plot(agg["nodes"], agg["value"], marker="o", linewidth=1.5, alpha=0.85, label=label_base)

        if show_quadratic and metric == "time_ms" and len(agg) >= 3:
            x = agg["nodes"].to_numpy(dtype=float)
            y = agg["value"].to_numpy(dtype=float)
            a, b, c = np.polyfit(x, y, 2)
            xq = np.linspace(x.min(), x.max(), 200)
            yq = a * xq**2 + b * xq + c
            plt.plot(xq, yq, linewidth=2.0, alpha=0.55, label=f"{label_base} (quad)")

        if show_n2 and metric == "time_ms" and len(agg) >= 2:
            n = agg["nodes"].to_numpy(dtype=float)
            y = agg["value"].to_numpy(dtype=float)
            n2 = n ** 2
            denom = float(np.dot(n2, n2))
            if denom > 0:
                k = float(np.dot(n2, y)) / denom
                plt.plot(agg["nodes"], k * n2, linestyle=":", linewidth=2.0, alpha=0.6, label=f"{label_base} (n^2)")

        # If comparing chromatic numbers on kneser graphs, overlay baseline χ.
        if metric == "chromatic" and _normalize(graph_type) == "kneser" and len(agg) >= 1:
            baseline = [_kneser_baseline_chromatic(int(n)) for n in agg["nodes"].to_list()]
            if any(v is not None for v in baseline):
                yb = np.array([float(v) if v is not None else np.nan for v in baseline], dtype=float)
                plt.plot(agg["nodes"], yb, linestyle="--", linewidth=2.0, alpha=0.7, label=f"{label_base} (baseline χ)")

    plt.xlabel("Number of Nodes")
    ylabel = "CPU Time (ms)" if metric == "time_ms" else metric
    plt.ylabel(ylabel)
    plt.title(f"{metric} vs Nodes — comparison")

    # Optional log scaling
    if logx:
        plt.xscale("log")
    if logy:
        plt.yscale("log")

    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=160)
    plt.close()
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Plot metrics from time.csv")
    parser.add_argument("--csv", default="time.csv", help="Path to time.csv (default: time.csv)")
    parser.add_argument("--out", default=None, help="Output image path")

    subparsers = parser.add_subparsers(dest="command", required=False)

    p_single = subparsers.add_parser("single", help="Plot one (method, graph_type) series")
    p_single.add_argument("method", help="Algorithm method name (e.g., Greedy, DSATUR, RLF, BruteForce, WelshPowell, Genetic)")
    p_single.add_argument("graph_type", help="Graph type/family (e.g., random, complete, bipartite, planar, chordal, sparse, mycielski, kneser, hard)")
    p_single.add_argument("--metric", default="time_ms", help="Metric to plot vs nodes (default: time_ms). Example: chromatic")
    p_single.add_argument("--logx", action="store_true", help="Log-scale the x-axis (nodes)")
    p_single.add_argument("--logy", action="store_true", help="Log-scale the y-axis (metric)")

    p_compare = subparsers.add_parser("compare", help="Compare multiple method/graph_type series on one plot")
    p_compare.add_argument(
        "--series",
        action="append",
        required=True,
        help="Series spec as 'Method:graph_type' (repeat for multiple). Example: --series Greedy:planar --series DSATUR:complete",
    )
    p_compare.add_argument("--quad", action="store_true", help="Also overlay quadratic fit per series")
    p_compare.add_argument("--n2", action="store_true", help="Also overlay scaled O(n^2) curve per series")
    p_compare.add_argument("--metric", default="time_ms", help="Metric to plot vs nodes (default: time_ms). Example: chromatic")
    p_compare.add_argument("--logx", action="store_true", help="Log-scale the x-axis (nodes)")
    p_compare.add_argument("--logy", action="store_true", help="Log-scale the y-axis (metric)")

    args = parser.parse_args()

    # Backwards compatibility: if user runs `python plot.py METHOD GRAPH_TYPE`, treat as single.
    # (argparse can't handle both cleanly without inspecting argv, so we expose `single` and keep the old behavior below.)
    df = load_time_csv(args.csv)

    if args.command is None:
        raise ValueError("Please use 'single' or 'compare' subcommand. Example: python3 plot.py single Greedy planar")

    if args.command == "single":
        if args.metric == "chromatic":
            _print_bucketed_summary(df, args.method, args.graph_type, metric=args.metric)
            # If Kneser graphs, also print correctness vs baseline
            if _normalize(args.graph_type) == "kneser":
                corr = _kneser_correctness(df, args.method, args.graph_type, metric=args.metric)
                total = corr.get("total", 0)
                correct = corr.get("correct", 0)
                unknown = corr.get("unknown_baseline", 0)
                mismatches = corr.get("mismatches", 0)
                if total > 0:
                    pct = 100.0 * correct / total
                    print(f"Kneser correctness ({args.method} / {args.graph_type}): {correct}/{total} correct ({pct:.1f}%), mismatches={mismatches}, unknown_baseline={unknown}")
                    for b, d in corr["per_bucket"].items():
                        bt = d.get("total", 0)
                        bc = d.get("correct", 0)
                        if bt > 0:
                            print(f"  Bucket {b}: {bc}/{bt} correct ({100.0 * bc / bt:.1f}%)")
                else:
                    print("Kneser correctness: no usable rows found to evaluate")
        out_path = plot_time_vs_nodes(
            df,
            args.method,
            args.graph_type,
            out_path=args.out,
            metric=args.metric,
            logx=bool(getattr(args, "logx", False)),
            logy=bool(getattr(args, "logy", False)),
        )
    else:
        selections: List[Tuple[str, str]] = []
        for spec in args.series:
            if ":" not in spec:
                raise ValueError(f"Invalid --series '{spec}'. Expected 'Method:graph_type'.")
            m, gt = spec.split(":", 1)
            selections.append((m.strip(), gt.strip()))

        if args.metric == "chromatic":
            for method, graph_type in selections:
                _print_bucketed_summary(df, method, graph_type, metric=args.metric)
                if _normalize(graph_type) == "kneser":
                    corr = _kneser_correctness(df, method, graph_type, metric=args.metric)
                    total = corr.get("total", 0)
                    correct = corr.get("correct", 0)
                    unknown = corr.get("unknown_baseline", 0)
                    mismatches = corr.get("mismatches", 0)
                    if total > 0:
                        pct = 100.0 * correct / total
                        print(f"Kneser correctness ({method} / {graph_type}): {correct}/{total} correct ({pct:.1f}%), mismatches={mismatches}, unknown_baseline={unknown}")
                        for b, d in corr["per_bucket"].items():
                            bt = d.get("total", 0)
                            bc = d.get("correct", 0)
                            if bt > 0:
                                print(f"  Bucket {b}: {bc}/{bt} correct ({100.0 * bc / bt:.1f}%)")
                    else:
                        print("Kneser correctness: no usable rows found to evaluate")

        out_path = plot_compare_time_vs_nodes(
            df,
            selections,
            out_path=args.out or "comparison_cpu_time_vs_nodes.png",
            show_quadratic=args.quad,
            show_n2=args.n2,
            metric=args.metric,
            logx=bool(getattr(args, "logx", False)),
            logy=bool(getattr(args, "logy", False)),
        )

    print(f"Saved: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
