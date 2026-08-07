import os
import time
import numpy as np
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = "bolt+s://db-e2b34eda.databases.cognodb.com"
USER = "cognodb"
PASSWORD = "8d215bda0197bae73ce3a73307b81b8a"


def measure_workload(driver, cypher_query, params=None, iterations=100, warmup=10):
    latencies = []

    # 1. Warm-up phase (excluded from statistical analysis)
    with driver.session() as session:
        for _ in range(warmup):
            session.run(cypher_query, params or {})

    # 2. Measurement phase
    for _ in range(iterations):
        t0 = time.perf_counter()
        with driver.session() as session:
            session.run(cypher_query, params or {})
        t1 = time.perf_counter()
        latencies.append((t1 - t0) * 1000)  # Convert seconds to milliseconds

    p50 = np.percentile(latencies, 50)
    p95 = np.percentile(latencies, 95)
    return round(p50, 2), round(p95, 2)


def run_all_benchmarks(uri, user, password):
    driver = GraphDatabase.driver(uri, auth=(user, password))

    queries = {
        "1-Hop Traversal": "MATCH (p:Person {id: 1})-[r:FRIEND]->(m) RETURN count(m)",
        "2-Hop Traversal": "MATCH (p:Person {id: 1})-[r1:FRIEND]->()-[r2:FRIEND]->(m) RETURN count(m)",
        "3-Hop Traversal": "MATCH (p:Person {id: 1})-[r1:FRIEND]->()-[r2:FRIEND]->()-[r3:FRIEND]->(m) RETURN count(m)",
        "Point Lookup": "MATCH (p:Person {id: 500}) RETURN p",
        "Aggregation": "MATCH (p:Person)-[r:FRIEND]->() RETURN p.id, count(r) ORDER BY count(r) DESC LIMIT 10",
    }

    results = {}
    print("--- RUNNING BENCHMARK WORKLOADS ---")
    for name, query in queries.items():
        p50, p95 = measure_workload(driver, query)
        results[name] = {"p50_ms": p50, "p95_ms": p95}
        print(f"[{name}] p50: {p50} ms | p95: {p95} ms")

    driver.close()
    return results


if __name__ == "__main__":
    run_all_benchmarks(URI, USER, PASSWORD)