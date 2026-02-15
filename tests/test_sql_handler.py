import os

import pytest

from modules.sql_handler import PostgresHandler


class FakeCursor:
    def __init__(self):
        self.calls = []

    def execute(self, sql, params=None):
        self.calls.append((sql, params))


def test_table_for_request_type():
    h = PostgresHandler(host="x", port=1, user="u", password="p", database="d")
    assert h._table_for_request_type("forecast") == "raw.tomorrow_forecast_raw"
    assert h._table_for_request_type("history") == "raw.tomorrow_history_raw"
    with pytest.raises(ValueError):
        h._table_for_request_type(None)


def test_insert_records_deletes_and_inserts(monkeypatch, tmp_path):
    # make Json a passthrough so we can inspect params easily
    import modules.sql_handler as sql_mod

    monkeypatch.setattr(sql_mod, "Json", lambda x: x)

    cursor = FakeCursor()
    handler = PostgresHandler(host="x", port=1, user="u", password="p", database="d")

    file_path = "/some/path/raw_tomorrow_20260214T120000_20260214T130000.json.gz"
    records = [
        {"request_type": "forecast", "lat": 1.0, "lon": 2.0, "fetched_at": "t1", "payload": {"a": 1}},
        {"request_type": "forecast", "lat": 3.0, "lon": 4.0, "fetched_at": "t2", "payload": {"b": 2}},
    ]

    handler.insert_records(cursor, file_path, records)

    # first call should be DELETE
    assert cursor.calls[0][0].strip().startswith("DELETE FROM raw.tomorrow_forecast_raw")
    assert cursor.calls[0][1] == (os.path.basename(file_path),)

    # next two calls are inserts
    assert "INSERT INTO raw.tomorrow_forecast_raw" in cursor.calls[1][0]
    assert "INSERT INTO raw.tomorrow_forecast_raw" in cursor.calls[2][0]
    # params: request_type, lat, lon, fetched_at, source_file, payload
    assert cursor.calls[1][1][0] == "forecast"
    assert cursor.calls[1][1][4] == os.path.basename(file_path)
    assert cursor.calls[1][1][5] == {"a": 1}
