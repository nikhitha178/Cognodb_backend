import os
import time
import numpy as np
import pandas as pd
from neo4j import GraphDatabase

from benchmark import URI, USER, PASSWORD

# Set to False since your 1M dataset is already in the database
INGEST_DATA = False


def measure_workload_safe(
    driver, cypher_query, params=None, iterations=100, warmup=5
):
    latencies = []

    def run_query_tx(tx, query, parameters):
        result = tx.run(query, parameters)
        # Force full consumption of result records before returning
        return result.consume()

    # 1. Warm-up phase
    for _ in range(warmup):
        try:
            with driver.session() as session:
                session.execute_read(run_query_tx, cypher_query, params or {})
        except Exception as e:
            print(f"  [Warmup Retry Triggered]: {e}")

    # 2. Measurement phase
    for _ in range(iterations):
        t0 = time.perf_counter()
        try:
            with driver.session() as session:
                session.execute_read(run_query_tx, cypher_query, params or {})
            t1 = time.perf_counter()
            latencies.append((t1 - t0) * 1000)
        except Exception as e:
            print(f"  [Measurement Iteration Failed]: {e}")

    if not latencies:
        return 0.0, 0.0

    p50 = np.percentile(latencies, 50)
    p95 = np.percentile(latencies, 95)
    return round(p50, 2), round(p95, 2)


def run_scale_benchmarks(driver):
    # Reduced iterations for resource-intensive full-graph aggregations
    query_configs = {
        "1-Hop Traversal": (
            "MATCH (p:Person {id: 1})-[r:FRIEND]->(m) RETURN count(m)",
            50,
        ),
        "2-Hop Traversal": (
            (
                "MATCH (p:Person {id:"
                " 1})-[r1:FRIEND]->()-[r2:FRIEND]->(m) RETURN count(m)"
            ),
            50,
        ),
        "3-Hop Traversal": (
            (
                "MATCH (p:Person {id:"
                " 1})-[r1:FRIEND]->()-[r2:FRIEND]->()-[r3:FRIEND]->(m) RETURN"
                " count(m)"
            ),
            30,
        ),
        "Point Lookup": ("MATCH (p:Person {id: 5000}) RETURN p", 50),
        "Aggregation": (
            (
                "MATCH (p:Person)-[r:FRIEND]->() RETURN p.id, count(r) ORDER BY"
                " count(r) DESC LIMIT 10"
            ),
            15,
        ),
    }

    print("\n--- RUNNING 1M EDGE LATENCY BENCHMARKS ---")
    results = {}
    for name, (query, iters) in query_configs.items():
        print(f"Running [{name}] ({iters} iterations)...")
        p50, p95 = measure_workload_safe(driver, query, iterations=iters)
        results[name] = {"p50_ms": p50, "p95_ms": p95}
        print(f"  -> [{name}] p50: {p50} ms | p95: {p95} ms")

    return results


if __name__ == "__main__":
    driver = GraphDatabase.driver(
        URI,
        auth=(USER, PASSWORD),
        max_connection_lifetime=300,
        liveness_check_timeout=30,
    )

    try:
        if INGEST_DATA:
            # Re-ingest logic omitted since dataset is already loaded
            pass

        benchmarks = run_scale_benchmarks(driver)
    finally:
        driver.close()
