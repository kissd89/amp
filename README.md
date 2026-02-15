# Take Home Assignment

## Overview
This project ingests Tomorrow.io forecast and recent history data for 10 fixed geolocations on an hourly schedule using Airflow. Raw API responses are stored in a local data lake as gzip JSON files and loaded into Postgres. A dbt project builds curated marts for analysis and a Jupyter notebook visualizes the results.

## Architecture
- **Airflow** orchestrates ingestion and dbt runs.
- **Postgres** stores raw JSON and file-level metadata.
- **dbt** transforms raw data into analytics marts.
- **Jupyter** supports interactive exploration.

The ingestion logic is organized into reusable classes under `modules/`:
- `TomorrowApiClient` for API requests.
- `DataLakeHandler` for writing gzip JSON files.
- `PostgresHandler` for record and file-level inserts.
- `DbtRunner` for running dbt.

**Airflow** was chosen because it provides scheduling, retries, and operational visibility. The tool is mature, reliable and enables the users to customize the logic based on the needs. Additionally, I have the most experience with Airflow considering any orchestration tool.

**Compressed JSON**: In this data lake, the code uses json.gz files to store the data. The reason behind that is that I want to have the ingested data in a state as close as coming from the source as possible. This way, I have the ability to go back to the source if needed, without needing the reingest data from it. Most of the time APIs enable extracting data in JSON format, this means that I could store data coming from multiple APIs in the data lake, compressed, because it saves space and money. JSON format is easily transformable to more modern formats like Parquet, ORC or even add Iceberg on top of it if needed.

**dbt**: dbt is the transformation tool I use for curating the data and prepare it for the jupyter notebook visualization. I like to use it, because it's easy to use, complex business logic can be broken down into smaller pieces. dbt is based on SQL and enhances it by Python. Additionally, I have experience using dbt with multiple warehouses.

## Prerequisites
Set these environment variables (e.g. in a `.env` file):

- `POSTGRES_PASSWORD`
- `AIRFLOW_DB_PASSWORD`
- `TOMORROW_API_KEY`

## Run the system
The repository uses UV for package and depencency management, Taskfile for command generation and ease of use, docker compose for the minimal infrastructure setup (start Docker Desktop or similar that uses docker daemon).

Airflow and Jupyter services have separate Dockerfiles and dependencies defined in requirement.in files. The files are compiled and dependencies are installed during runtime.

Airflow v3 uses Simple Auth Manager by default that I haven't changed. The user name and password to log in on the UI are generated under .airflow folder. (.airflow/simple_auth_manager_passwords.json.generated). The generation happens during the first start of the service (in this case first successful start of docker compose!)

Create virtual environment by running:

```
task ui
```

Activate the new virtual environment:

```
source .venv/bin/activate
```

Install dependencies for tests:

```
task i
```

Run Ruff linter and fix issues if there's any (optional):

```
task rf
```

Run tests:

```
task t
```

Start infrastrcuture and services:

```
task up
```

Airflow UI: http://localhost:8080

Trigger the DAG named `tomorrow_ingest_dag`. The DAG will:
1. Fetch Tomorrow.io data for each location and write a file to `data_lake/` named `raw_tomorrow_<start>_<end>.json.gz` (timestamps truncated to the hour, e.g. `raw_tomorrow_20260214T120000_20260214T130000.json.gz`).
2. Load records into `raw.tomorrow_raw` in Postgres.
3. Run dbt models to build analytics tables.

Jupyter Notebook: http://localhost:8888 (open `analysis.ipynb`)
Run the cells.

## dbt project
The dbt project lives in `dbt/` and uses the same Postgres connection as the pipeline.

Run it manually inside the Airflow container:

```
docker compose exec airflow dbt run --project-dir /opt/airflow/dbt --profiles-dir /opt/airflow/dbt
```

## Query examples
The dbt marts answer the following questions, you can check the result in Jupyter when you run all cells:

- Latest temperature and wind speed per geolocation: `analytics.mart_latest_readings`
- Hourly time series from 1 day ago to 5 days ahead: `analytics.mart_hourly_timeseries`

## Shut down
To shut down the processes and infrastructure type:

```
task down
```

## Notes
- The Tomorrow.io API key is required at runtime.
- The DAG uses the v4 forecast and recent history endpoints with hourly timesteps.
- If the API response shape changes, update the dbt staging model SQL.
- I used AI to assist me in preparing the solution!
