import os
import time
import pandas as pd
from neo4j import GraphDatabase

# Hardcode direct connection values (bypassing stale .env file)
URI = "bolt+s://db-e2b34eda.databases.cognodb.com"
USER = "cognodb"
PASSWORD = "8d215bda0197bae73ce3a73307b81b8a"

def ingest_batch(driver, csv_file="edges_100k.csv", batch_size=5000):
    if not os.path.exists(csv_file):
        raise FileNotFoundError(f"{csv_file} not found. Run download_dataset.py first.")

    df = pd.read_csv(csv_file)
    records = df.to_dict('records')
    total_edges = len(records)

    query = """
    UNWIND $batch AS row
    MERGE (a:Person {id: row.source})
    MERGE (b:Person {id: row.target})
    CREATE (a)-[:FRIEND]->(b)
    """

    print(f"Starting ingestion of {total_edges} relationships...")
    start_time = time.time()

    with driver.session() as session:
        session.run("CREATE INDEX person_id_idx IF NOT EXISTS FOR (p:Person) ON (p.id)")

        total_batches = (total_edges + batch_size - 1) // batch_size
        for i in range(0, total_edges, batch_size):
            batch = records[i:i + batch_size]
            session.run(query, batch=batch)
            current_batch = (i // batch_size) + 1
            print(f"Progress: Batch {current_batch}/{total_batches} committed.")

    wall_clock = time.time() - start_time
    edges_per_sec = total_edges / wall_clock

    print("\n--- INGESTION METRICS ---")
    print(f"Total Relationships: {total_edges}")
    print(f"Total Wall-Clock Time: {wall_clock:.2f} seconds")
    print(f"Throughput: {edges_per_sec:.2f} edges/second\n")

    return {
        "total_edges": total_edges,
        "wall_clock_sec": round(wall_clock, 2),
        "edges_per_sec": round(edges_per_sec, 2)
    }

if __name__ == "__main__":
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    try:
        ingest_batch(driver)
    finally:
        driver.close()