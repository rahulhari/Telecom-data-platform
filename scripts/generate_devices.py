from faker import Faker
import pandas as pd
import random
import os

fake = Faker()

regions = ["Chennai", "Bengaluru", "Mumbai", "Delhi"]
vendors = ["Nokia", "Ericsson", "Cisco"]
device_types = ["Router", "BaseStation"]

devices = []

for i in range(1, 101):
    devices.append({
        "device_id": f"D{i:03}",
        "device_name": f"Device-{i}",
        "region": random.choice(regions),
        "vendor": random.choice(vendors),
        "device_type": random.choice(device_types)
    })

df = pd.DataFrame(devices)

out_path = "data/raw/devices.csv"
os.makedirs(os.path.dirname(out_path), exist_ok=True)
df.to_csv(out_path, index=False)

print("Generated devices.csv")
