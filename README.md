# CognoDB Cloud Performance Benchmark

## System Configuration
- **Database Engine:** CognoDB Cloud
- **Dataset Size:** 100,000 Edges (Social Graph)
- **Node Count:** ~10,000 `Person` nodes

---

## 1. Data Ingestion Performance

| Metric | Result |
| :--- | :--- |
| **Total Relationships** | 99,988 |
| **Wall-Clock Load Time** | *[Insert Wall-Clock Time, e.g., 12.45s]* |
| **Ingestion Throughput** | *[Insert Throughput, e.g., 8031.16 edges/sec]* |

---

## 2. Query Latency Benchmarks (100 Iterations, 10 Warmups)

| Workload | Query Type | p50 Latency (ms) | p95 Latency (ms) |
| :--- | :--- | :--- | :--- |
| **1-Hop Traversal** | Outgoing Friends Count | *[Insert p50]* | *[Insert p95]* |
| **2-Hop Traversal** | Friends-of-Friends Count | *[Insert p50]* | *[Insert p95]* |
| **3-Hop Traversal** | Extended Network Count | *[Insert p50]* | *[Insert p95]* |
| **Point Lookup** | Node Lookup by ID | *[Insert p50]* | *[Insert p95]* |
| **Aggregation** | Top-10 Degrees | *[Insert p50]* | *[Insert p95]* |

---

## How to Run
1. Install dependencies:
   ```bash
   pip install neo4j pandas numpy python-dotenv