import os
import pandas as pd

in_path = "/Users/rahulhari/Documents/telecom-data-platform/scripts/data/raw/metrics.csv"
out_path = "/Users/rahulhari/Documents/telecom-data-platform/scripts/data/processed/metrics_clean.csv"

df = pd.read_csv(in_path)

df = df.drop_duplicates()

df = df[
    (df["cpu_usage"].between(0, 100)) &
    (df["memory_usage"].between(0, 100)) &
    (df["packet_loss"].between(0, 100))
]

os.makedirs(os.path.dirname(out_path), exist_ok=True)
df.to_csv(out_path, index=False)