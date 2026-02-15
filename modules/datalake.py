import gzip
import json
from pathlib import Path

import pendulum


class DataLakeHandler:
    def __init__(self, data_lake_root: Path) -> None:
        """Initialize a handler rooted at the data lake path."""
        self.data_lake_root = Path(data_lake_root)

    def write_records(
        self,
        *,
        subfolder: str,
        fetched_at: pendulum.DateTime,
        records: list[dict],
    ) -> Path:
        """Write records to a partitioned gzip JSON file and return its path."""
        partition_path = Path(fetched_at.format("YYYY")) / fetched_at.format("MM") / fetched_at.format("DD") / fetched_at.format("HH")
        data_lake_dir = self.data_lake_root / subfolder / partition_path
        data_lake_dir.mkdir(parents=True, exist_ok=True)
        # Use the hour-truncated start and end times in the filename
        start = fetched_at.start_of("hour")
        end = start.add(hours=1)
        file_name = f"raw_tomorrow_{start.format('YYYYMMDDTHHmmss')}_{end.format('YYYYMMDDTHHmmss')}.json.gz"
        file_path = data_lake_dir / file_name

        with gzip.open(file_path, "wt", encoding="utf-8") as handle:
            json.dump(records, handle)

        return file_path
