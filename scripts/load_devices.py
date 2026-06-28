import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from pathlib import Path

# DB config via environment variables (safer for credentials)
username = os.environ.get("DB_USER", "root")
password = os.environ.get("DB_PASSWORD", "your_password")
host = os.environ.get("DB_HOST", "localhost")
port = int(os.environ.get("DB_PORT", 3306))
database = os.environ.get("DB_NAME", "telecom_db")

# Build MySQL URL and try to connect; if it fails, we'll fallback to SQLite
mysql_url = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}"
engine = create_engine(mysql_url)

# Resolve devices.csv path robustly: check script's data/, parent data/, and CWD
script_dir = Path(__file__).resolve().parent
candidates = [
    script_dir / "data" / "raw" / "devices.csv",
    script_dir.parent / "data" / "raw" / "devices.csv",
    Path.cwd() / "data" / "raw" / "devices.csv",
]

for p in candidates:
    if p.exists():
        data_path = p
        break
else:
    raise FileNotFoundError(
        f"Cannot find devices.csv. Checked: {[str(x) for x in candidates]}"
    )

df = pd.read_csv(data_path)

# Try writing to the configured DB, fallback to SQLite file on failure
try:
    # test connection
    with engine.connect():
        pass
except OperationalError:
    # fallback to SQLite in data/processed/telecom.db
    sqlite_dir = script_dir.parent / "data" / "processed"
    sqlite_dir.mkdir(parents=True, exist_ok=True)
    sqlite_path = sqlite_dir / "telecom.db"
    sqlite_url = f"sqlite:///{sqlite_path}"
    engine = create_engine(sqlite_url)
    print(f"Could not connect to MySQL; falling back to SQLite at {sqlite_path}")

df.to_sql(
    name="dim_device",
    con=engine,
    if_exists="replace",
    index=False
)

print("Data loaded successfully")
