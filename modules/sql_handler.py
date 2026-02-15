import gzip
import json
import os

from psycopg2 import connect
from psycopg2.extras import Json


class PostgresHandler:
    def __init__(
        self,
        *,
        host: str,
        port: int,
        user: str,
        password: str,
        database: str,
    ) -> None:
        """Initialize a Postgres handler with connection parameters."""
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database

    def load_raw(self, *, file_path: str) -> int:
        """Load a data lake file into raw tables and return record count."""
        with gzip.open(file_path, "rt", encoding="utf-8") as handle:
            records = json.load(handle)
        with connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            dbname=self.database,
        ) as conn:
            with conn.cursor() as cursor:
                self.insert_records(cursor, file_path, records)
            conn.commit()

        return len(records)

    def insert_records(self, cursor, file_path: str, records: list[dict]) -> None:
        """Insert record-level rows into the appropriate raw table."""
        source_file = os.path.basename(file_path)

        if not records:
            return

        request_type = records[0].get("request_type")
        table_name = self._table_for_request_type(request_type)

        cursor.execute(
            f"DELETE FROM {table_name} WHERE source_file = %s",
            (source_file,),
        )

        insert_sql = (
            f"INSERT INTO {table_name} "
            "(request_type, lat, lon, fetched_at, source_file, payload) "
            "VALUES (%s, %s, %s, %s, %s, %s)"
        )
        for record in records:
            cursor.execute(
                insert_sql,
                (
                    record["request_type"],
                    record["lat"],
                    record["lon"],
                    record["fetched_at"],
                    source_file,
                    Json(record["payload"]),
                ),
            )

    def _table_for_request_type(self, request_type: str | None) -> str:
        """Return the raw table name for the given request type."""
        if request_type == "forecast":
            return "raw.tomorrow_forecast_raw"
        if request_type == "history":
            return "raw.tomorrow_history_raw"
        raise ValueError(f"Unknown request_type: {request_type}")

