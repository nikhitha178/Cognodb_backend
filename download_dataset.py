import pandas as pd
import numpy as np

print("Generating 100,000 social graph relationships locally...")

# Generate 100,000 edges across 10,000 unique node IDs
num_edges = 100000
num_nodes = 10000

np.random.seed(42) # Pin seed for exact benchmark reproducibility
sources = np.random.randint(1, num_nodes, size=num_edges)
targets = np.random.randint(1, num_nodes, size=num_edges)

# Ensure no self-loops
mask = sources != targets
df = pd.DataFrame({'source': sources[mask], 'target': targets[mask]})

df.to_csv("edges_100k.csv", index=False)
print(f"Successfully generated edges_100k.csv with {len(df)} relationships.")