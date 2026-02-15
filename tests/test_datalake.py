import gzip
import json

import pendulum

from modules.datalake import DataLakeHandler


def test_write_records_creates_hour_truncated_file_and_contents(tmp_path):
    root = tmp_path / "data_lake"
    handler = DataLakeHandler(root)

    fetched_at = pendulum.datetime(2026, 2, 14, 12, 30, tz="UTC")
    records = [{"request_type": "forecast", "lat": 1.0, "lon": 2.0, "fetched_at": str(fetched_at), "payload": {"k": "v"}}]

    path = handler.write_records(subfolder="forecast", fetched_at=fetched_at, records=records)

    # file exists
    assert path.exists()

    # filename contains hour-truncated start and end
    start = fetched_at.start_of("hour").format("YYYYMMDDTHHmmss")
    end = fetched_at.start_of("hour").add(hours=1).format("YYYYMMDDTHHmmss")
    assert start in path.name
    assert end in path.name

    # content is gzip JSON with the records
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        data = json.load(handle)
    assert data == records
