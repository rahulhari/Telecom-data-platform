from datetime import datetime, timedelta
import random

import pandas as pd

devices = pd.read_csv("data/raw/devices.csv")

alarm_types = [
    "Link Down",
    "High CPU",
    "High Memory",
    "Packet Loss",
    "Power Failure"
]

severities = [
    "Critical",
    "Major",
    "Minor"
]

statuses = [
    "Open",
    "Closed"
]

records = []

for i in range(1, 5001):
    random_device = devices.sample(1).iloc[0]

    records.append({
        "alarm_id": f"A{i:06}",
        "alarm_timestamp": datetime.now() - timedelta(
            minutes=random.randint(0, 43200)
        ),
        "device_id": random_device["device_id"],
        "severity": random.choice(severities),
        "alarm_type": random.choice(alarm_types),
        "status": random.choice(statuses)
    })

alarms_df = pd.DataFrame(records)

alarms_df.to_csv(
    "data/raw/alarms.csv",
    index=False
)

print(f"Generated {len(alarms_df):,} alarm records")
