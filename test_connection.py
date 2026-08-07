import os
from neo4j import GraphDatabase

# Replace with your REAL CognoDB URI and password from the console
URI = "bolt+s://db-e2b34eda.databases.cognodb.com"  # Replace c0-1234abcd
USER = "cognodb"
PASSWORD = os.getenv("COGNODB_PASSWORD", "8d215bda0197bae73ce3a73307b81b8a")

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

def run_first_query():
    query = "RETURN 'Hello from CognoDB!' AS greeting"
    with driver.session() as session:
        result = session.run(query)
        record = result.single()
        print(record["greeting"])

if __name__ == "__main__":
    try:
        run_first_query()
    finally:
        driver.close()