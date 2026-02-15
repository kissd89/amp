import os
from pathlib import Path

import pendulum
from airflow.sdk import dag, task

from modules.api_client import TomorrowApiClient
from modules.config import require_env
from modules.datalake import DataLakeHandler
from modules.dbt_runner import DbtRunner
from modules.sql_handler import PostgresHandler

LOCATIONS = [
    (25.8600, -97.4200),
    (25.9000, -97.5200),
    (25.9000, -97.4800),
    (25.9000, -97.4400),
    (25.9000, -97.4000),
    (25.9200, -97.3800),
    (25.9400, -97.5400),
    (25.9400, -97.5200),
    (25.9400, -97.4800),
    (25.9400, -97.4400),
]

BASE_URL = "https://api.tomorrow.io/v4/weather"


@dag(
    schedule="@hourly",
    start_date=pendulum.datetime(2026, 2, 14, 20, tz="UTC"),
    catchup=False,
    tags=["tomorrow", "ingest"],
)
def tomorrow_ingest_dag():
    """DAG that fetches Tomorrow.io data, loads Postgres, and runs dbt."""
    def _fetch_and_store(request_type: str, endpoint: str, subfolder: str) -> dict:
        """Fetch Tomorrow.io records and persist them to the data lake."""
        api_key = require_env("TOMORROW_API_KEY")
        data_lake_root = Path(os.environ.get("DATA_LAKE_DIR", "/opt/airflow/data_lake"))
        fetched_at = pendulum.now("UTC")

        api_client = TomorrowApiClient(
            api_key=api_key,
            locations=LOCATIONS,
            base_url=BASE_URL
        )
        records = api_client.fetch_records(request_type, endpoint, fetched_at)

        data_lake = DataLakeHandler(data_lake_root)
        file_path = data_lake.write_records(
            subfolder=subfolder,
            fetched_at=fetched_at,
            records=records,
        )

        return {"file_path": str(file_path)}

    @task
    def fetch_forecast() -> dict:
        """Fetch forecast data and return file metadata."""
        return _fetch_and_store("forecast", "forecast", "forecast")

    @task
    def fetch_history() -> dict:
        """Fetch recent history data and return file metadata."""
        return _fetch_and_store("history", "history/recent", "history")

    @task
    def load_to_postgres(file_info: dict) -> int:
        """Load a data lake file into Postgres raw tables."""
        pg_host = require_env("PGHOST")
        pg_port = int(require_env("PGPORT"))
        pg_user = require_env("PGUSER")
        pg_password = require_env("PGPASSWORD")
        pg_database = require_env("PGDATABASE")

        file_path = file_info["file_path"]
        handler = PostgresHandler(
            host=pg_host,
            port=pg_port,
            user=pg_user,
            password=pg_password,
            database=pg_database,
        )
        return handler.load_raw(
            file_path=file_path,
        )

    @task
    def run_dbt() -> None:
        """Execute dbt models to build analytics marts."""
        project_dir = os.environ.get("DBT_PROJECT_DIR", "/opt/airflow/dbt")
        profiles_dir = os.environ.get("DBT_PROFILES_DIR", project_dir)
        DbtRunner(project_dir=project_dir, profiles_dir=profiles_dir).run()

    forecast_file = fetch_forecast()
    forecast_load = load_to_postgres.override(task_id="load_to_postgres_forecast")(forecast_file)
    history_file = fetch_history()
    history_load = load_to_postgres.override(task_id="load_to_postgres_history")(history_file)
    dbt_task = run_dbt()

    [forecast_file >> forecast_load] >> dbt_task
    [history_file >> history_load] >> dbt_task


tomorrow_ingest_dag()
