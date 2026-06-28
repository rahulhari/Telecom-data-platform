from datetime import datetime, timedelta
import random

import pandas as pd

devices = pd.read_csv("data/raw/devices.csv")

records = []

end_date = datetime.now()
start_date = end_date - timedelta(days=30)

timestamps = pd.date_range(
    start=start_date,
    end=end_date,
    freq="h"
)

for ts in timestamps:
    for _, device in devices.iterrows():
        records.append({
            "metric_timestamp": ts,
            "device_id": device["device_id"],
            "cpu_usage": round(random.uniform(10, 95), 2),
            "memory_usage": round(random.uniform(20, 90), 2),
            "latency_ms": round(random.uniform(5, 150), 2),
            "packet_loss": round(random.uniform(0, 5), 2)
        })

metrics_df = pd.DataFrame(records)

metrics_df.to_csv(
    "data/raw/metrics.csv",
    index=False
)

print(f"Generated {len(metrics_df):,} metric records")
