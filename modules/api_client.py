import time
from typing import Iterable

import httpx
import pendulum


class TomorrowApiClient:
    def __init__(
        self,
        *,
        api_key: str,
        locations: Iterable[tuple[float, float]],
        base_url: str,
        timeout: int = 30,
        max_retries: int = 8,
    ) -> None:
        """Initialize the Tomorrow.io API client."""
        self.api_key = api_key
        self.locations = list(locations)
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    def fetch_records(self, request_type: str, endpoint: str, fetched_at: pendulum.DateTime) -> list[dict]:
        """Fetch Tomorrow.io data for all locations and return normalized records."""
        records: list[dict] = []
        with httpx.Client(timeout=self.timeout) as client:
            for lat, lon in self.locations:
                location = f"{lat},{lon}"
                response = self._request_with_retry(
                    client,
                    f"{self.base_url}/{endpoint}",
                    params={
                        "location": location,
                        "timesteps": "1h",
                        "units": "metric",
                        "apikey": self.api_key,
                    },
                )
                records.append(
                    {
                        "request_type": request_type,
                        "lat": lat,
                        "lon": lon,
                        "fetched_at": fetched_at.to_iso8601_string(),
                        "payload": response.json(),
                    }
                )
        return records

    def _request_with_retry(
        self,
        client: httpx.Client,
        url: str,
        params: dict,
    ) -> httpx.Response:
        last_response: httpx.Response | None = None
        base_delay = 2
        for attempt in range(1, self.max_retries + 1):
            response = client.get(url, params=params)
            last_response = response
            if response.status_code == 429 or 500 <= response.status_code < 600:
                retry_after = response.headers.get("Retry-After")
                delay = int(retry_after) if retry_after and retry_after.isdigit() else base_delay * attempt
                time.sleep(min(delay, 30))
                continue

            response.raise_for_status()
            return response

        if last_response is not None:
            last_response.raise_for_status()

        raise RuntimeError("No response received from Tomorrow API")
