import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from pathlib import Path
from typing import List, Tuple
from pymysql.err import IntegrityError

load_dotenv()

# Read and validate DB env vars, provide sensible defaults
mysql_user = os.getenv('MYSQL_USER') or ''
mysql_password = os.getenv('MYSQL_PASSWORD') or ''
mysql_host = os.getenv('MYSQL_HOST') or 'localhost'
port_env = os.getenv('MYSQL_PORT')
try:
    mysql_port = int(port_env) if port_env not in (None, '') else 3306
except ValueError:
    mysql_port = 3306
mysql_database = os.getenv('MYSQL_DATABASE') or ''

# Require at least user and database to be set for MySQL loader
if not mysql_user or not mysql_database:
    raise RuntimeError(
        "MYSQL_USER and MYSQL_DATABASE must be set in the environment (or .env) to load to MySQL."
    )

engine = create_engine(
    f"mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_database}"
)

tables = {
    "dim_device": "data/raw/devices.csv",
    "fact_metrics": "data/raw/metrics.csv",
    "fact_alarms": "data/raw/alarms.csv"
}

# Truncate all target tables first (reverse order to avoid FK constraint errors)
for t in reversed(list(tables.keys())):
    try:
        with engine.begin() as conn:
            conn.execute(text(f"TRUNCATE TABLE {t}"))
        print(f"Truncated table {t}")
    except Exception as e:
        print(f"Warning: could not truncate {t}: {e}")
        # Fallback to DELETE which works with foreign key constraints
        try:
            with engine.begin() as conn:
                conn.execute(text(f"DELETE FROM {t}"))
            print(f"Deleted rows from {t} as a fallback")
        except Exception as e2:
            print(f"Error: could not delete rows from {t}: {e2}")

# Resolve file paths relative to script, project root, or cwd
script_dir = Path(__file__).resolve().parent

def resolve_path(rel_path: str) -> Path:
    candidates = [
        script_dir / rel_path,
        script_dir.parent / rel_path,
        Path.cwd() / rel_path,
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(f"Could not find file for {rel_path}; checked: {[str(x) for x in candidates]}")

for table_name, file_path in tables.items():
    csv_path = resolve_path(file_path)
    df = pd.read_csv(csv_path)

    # Load table using DB-specific "ignore duplicates" insert
    cols: List[str] = list(df.columns)
    col_list = ", ".join(cols)
    placeholders = ", ".join(["%s"] * len(cols))

    dialect = engine.dialect.name
    if dialect == "mysql":
        # Use ON DUPLICATE KEY UPDATE to upsert; assume first column is PK and skip it in updates
        update_cols = [c for c in cols[1:]] if len(cols) > 1 else []
        if update_cols:
            update_clause = ", ".join([f"{c}=VALUES({c})" for c in update_cols])
            insert_sql = f"INSERT INTO {table_name} ({col_list}) VALUES ({placeholders}) ON DUPLICATE KEY UPDATE {update_clause}"
        else:
            insert_sql = f"INSERT INTO {table_name} ({col_list}) VALUES ({placeholders})"
    elif dialect == "sqlite":
        # Use REPLACE semantics for SQLite (replace existing row)
        insert_sql = f"INSERT OR REPLACE INTO {table_name} ({col_list}) VALUES ({placeholders})"
    else:
        insert_sql = f"INSERT INTO {table_name} ({col_list}) VALUES ({placeholders})"

    data: List[Tuple] = [tuple(x) for x in df[cols].to_numpy()]
    chunk_size = 5000
    raw_conn = engine.raw_connection()
    try:
        cursor = raw_conn.cursor()
        for i in range(0, len(data), chunk_size):
            chunk = data[i : i + chunk_size]
            try:
                cursor.executemany(insert_sql, chunk)
            except IntegrityError:
                # ignore integrity errors for DBs that don't support IGNORE
                pass
        raw_conn.commit()
    finally:
        try:
            cursor.close()
        except Exception:
            pass
        raw_conn.close()

    print(f"Loaded {len(df):,} rows into {table_name}")

print("Data load completed")
