import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from benchmark import run_all_benchmarks, URI, USER, PASSWORD


def plot_latencies(results, output_path="benchmark_results.png"):
    # Convert benchmark dict to DataFrame
    workloads = list(results.keys())
    p50_vals = [results[w]["p50_ms"] for w in workloads]
    p95_vals = [results[w]["p95_ms"] for w in workloads]

    df = pd.DataFrame({
        "Workload": workloads * 2,
        "Latency (ms)": p50_vals + p95_vals,
        "Percentile": ["p50 (Median)"] * len(workloads) + ["p95 (95th %)"] * len(workloads)
    })

    # Set visual styling
    sns.set_theme(style="whitegrid", palette="muted")
    plt.figure(figsize=(10, 6))

    ax = sns.barplot(
        data=df,
        x="Workload",
        y="Latency (ms)",
        hue="Percentile",
        palette=["#2b5c8f", "#d95f02"]
    )

    # Add data values on top of bars
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            ax.annotate(
                f"{height:.2f}ms",
                (p.get_x() + p.get_width() / 2., height),
                ha='center', va='bottom',
                fontsize=9, fontweight='bold',
                xytext=(0, 3), textcoords='offset points'
            )

    plt.title("CognoDB Query Latency Benchmarks (p50 vs p95)",
              fontsize=14, fontweight="bold", pad=15)
    plt.xlabel("Workload Type", fontsize=11, fontweight="bold")
    plt.ylabel("Latency (milliseconds)", fontsize=11, fontweight="bold")
    plt.xticks(rotation=15)
    plt.tight_layout()

    # Save visualization
    plt.savefig(output_path, dpi=300)
    print(f"Chart successfully saved to {output_path}")
    plt.close()


if __name__ == "__main__":
    print("Gathering benchmark data...")
    benchmark_data = run_all_benchmarks(URI, USER, PASSWORD)
    plot_latencies(benchmark_data)
