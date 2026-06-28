# Telecom Network Analytics ELT Pipeline

An end-to-end data engineering project that simulates telecom network operations and builds an automated ELT pipeline for analytics.

This project demonstrates data modeling, synthetic data generation, ELT workflows, workflow orchestration, and analytical reporting using telecom network data.

---

## Project Overview

Telecom networks continuously generate large volumes of operational data from routers, base stations, and network elements. This project simulates that environment by generating device performance metrics and alarm events.

The pipeline ingests raw data, loads it into MySQL, performs SQL-based transformations, and orchestrates the workflow using Apache Airflow.

### Business Questions

* Which regions experience the highest number of critical alarms?
* Which devices consistently show high CPU utilization?
* What is the average network latency by region?
* Which devices require proactive maintenance?

---

## Architecture

```text
+--------------------+
| Python Data Scripts|
+--------------------+
           |
           v
+--------------------+
|    Raw CSV Files   |
+--------------------+
           |
           v
+--------------------+
|       MySQL        |
|  Raw & Curated Data|
+--------------------+
           |
           v
+--------------------+
| SQL Transformations|
+--------------------+
           |
           v
+--------------------+
|  Apache Airflow    |
| Workflow Automation|
+--------------------+
```

Pipeline flow:

```text
Extract → Load → Transform (ELT)
```

---

## Technology Stack

| Category                 | Technology          |
| ------------------------ | ------------------- |
| Programming Language     | Python              |
| Database                 | MySQL               |
| Data Processing          | Pandas              |
| Database Connectivity    | SQLAlchemy, PyMySQL |
| Configuration Management | python-dotenv       |
| Workflow Orchestration   | Apache Airflow      |
| Version Control          | Git, GitHub         |

---

## Project Structure

```text
telecom-data-platform/

├── dags/
│   └── telecom_pipeline_dag.py
│
├── data/
│   ├── raw/
│   │   ├── devices.csv
│   │   ├── metrics.csv
│   │   └── alarms.csv
│   │
│   └── processed/
│
├── scripts/
│   ├── generate_devices.py
│   ├── generate_metrics.py
│   ├── generate_alarms.py
│   ├── load_to_mysql.py
│   └── transform_data.sql
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Data Model

The project uses a star schema.

```text
                    dim_device
                         |
                         |
             +-----------+-----------+
             |                       |
             |                       |
      fact_metrics            fact_alarms
```

### dim_device

| Column      | Description              |
| ----------- | ------------------------ |
| device_id   | Unique device identifier |
| device_name | Device name              |
| region      | Device location          |
| vendor      | Equipment vendor         |
| device_type | Router or Base Station   |

### fact_metrics

| Column           | Description                  |
| ---------------- | ---------------------------- |
| metric_timestamp | Metrics collection timestamp |
| device_id        | Device identifier            |
| cpu_usage        | CPU utilization (%)          |
| memory_usage     | Memory utilization (%)       |
| latency_ms       | Network latency (ms)         |
| packet_loss      | Packet loss (%)              |

### fact_alarms

| Column          | Description             |
| --------------- | ----------------------- |
| alarm_id        | Unique alarm identifier |
| alarm_timestamp | Alarm timestamp         |
| device_id       | Device identifier       |
| severity        | Critical, Major, Minor  |
| alarm_type      | Alarm category          |
| status          | Open or Closed          |

---

## Data Volume

The pipeline generates the following sample data:

* 100 network devices
* ~72,000 performance metric records
* 5,000 alarm events

---

## ELT Workflow

### Extract

Generate synthetic telecom data using Python scripts.

Generated files:

* devices.csv
* metrics.csv
* alarms.csv

### Load

Load raw datasets into MySQL using Pandas and SQLAlchemy.

### Transform

Perform SQL-based transformations and analytics within MySQL.

---

## Setup Instructions

### Clone the Repository

```bash
git clone https://github.com/<your-github-username>/telecom-data-platform.git

cd telecom-data-platform
```

### Create a Virtual Environment

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

#### macOS/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Create the MySQL Database

```sql
CREATE DATABASE telecom_db;
```

### Configure Environment Variables

Create a file named `.env`.

```env
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=telecom_db
```

### Generate Data

```bash
python scripts/generate_devices.py

python scripts/generate_metrics.py

python scripts/generate_alarms.py
```

### Load Data into MySQL

```bash
python scripts/load_to_mysql.py
```

---

## Example SQL Queries

### Critical Alarms by Region

```sql
SELECT
    d.region,
    COUNT(*) AS critical_alarm_count
FROM fact_alarms a
JOIN dim_device d
    ON a.device_id = d.device_id
WHERE a.severity = 'Critical'
GROUP BY d.region
ORDER BY critical_alarm_count DESC;
```

### Average Latency by Region

```sql
SELECT
    d.region,
    ROUND(AVG(m.latency_ms), 2) AS average_latency
FROM fact_metrics m
JOIN dim_device d
    ON m.device_id = d.device_id
GROUP BY d.region
ORDER BY average_latency DESC;
```

### Top Devices by CPU Usage

```sql
SELECT
    d.device_name,
    ROUND(AVG(m.cpu_usage), 2) AS average_cpu
FROM fact_metrics m
JOIN dim_device d
    ON m.device_id = d.device_id
GROUP BY d.device_name
ORDER BY average_cpu DESC
LIMIT 10;
```

---

## Apache Airflow Workflow

The ELT process is orchestrated using Apache Airflow.

### DAG Tasks

```text
generate_devices
        ↓
generate_metrics
        ↓
generate_alarms
        ↓
load_to_mysql
        ↓
run_transformations
```

### Features

* Task scheduling
* Dependency management
* Retry mechanisms
* Monitoring and logging

---

## Future Enhancements

* Containerize the pipeline using Docker
* Store raw data in Amazon S3
* Add data quality checks
* Implement dbt for SQL transformations
* Integrate Apache Kafka for streaming ingestion
* Process data using PySpark
* Build dashboards using Power BI
* Add CI/CD using GitHub Actions

---

## Key Learnings

* Data modeling using star schemas
* ELT pipeline design
* Synthetic data generation
* Automated data loading with Python
* SQL analytics and transformations
* Workflow orchestration using Apache Airflow

---

## Author

**Rahul Hari**

