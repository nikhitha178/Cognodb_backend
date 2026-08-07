import os
from download_dataset import generate_dataset
from test_connection import test_connection
from ingest import ingest_batch, URI, USER, PASSWORD
from benchmark import run_all_benchmarks
from neo4j import GraphDatabase

def run_full_pipeline():
    print("==========================================")
    print("   CognoDB Cloud Benchmark Suite Engine   ")
    print("==========================================\n")

    # Step 1: Verify Connection
    print("[1/4] Verifying connection...")
    test_connection()

    # Step 2: Prepare Dataset
    print("\n[2/4] Preparing dataset...")
    generate_dataset()

    # Step 3: Run Data Ingestion
    print("\n[3/4] Ingesting dataset...")
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    try:
        ingest_metrics = ingest_batch(driver)
    finally:
        driver.close()

    # Step 4: Run Workloads
    print("\n[4/4] Executing benchmark workloads...")
    bench_results = run_all_benchmarks()

    # Summary Output
    print("\n==========================================")
    print("          BENCHMARK SUMMARY MATRIX        ")
    print("==========================================")
    print(f"Dataset Size: {ingest_metrics['total_edges']} relationships")
    print(f"Wall-Clock Load Time: {ingest_metrics['wall_clock_sec']} s")
    print(f"Ingest Throughput: {ingest_metrics['edges_per_sec']} edges/s")
    print("------------------------------------------")
    for k, v in bench_results.items():
        print(f"{k}: p50={v['p50_ms']}ms, p95={v['p95_ms']}ms")
    print("==========================================\n")

if __name__ == "__main__":
    run_full_pipeline()