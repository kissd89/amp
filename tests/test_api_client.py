from unittest.mock import MagicMock

import pendulum

from modules.api_client import TomorrowApiClient


class FakeResponse:
    def __init__(self, status_code=200, json_data=None, headers=None, raise_exc=None):
        self.status_code = status_code
        self._json = json_data or {}
        self.headers = headers or {}
        self._raise_exc = raise_exc

    def json(self):
        return self._json

    def raise_for_status(self):
        if self._raise_exc:
            raise self._raise_exc


def test_fetch_records_returns_normalized_records(monkeypatch):
    fake_resp = FakeResponse(status_code=200, json_data={"hello": "world"})

    # mock the Client context manager to return an object with get()
    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.__exit__.return_value = False
    mock_client.get.return_value = fake_resp

    monkeypatch.setattr("httpx.Client", lambda timeout: mock_client)

    client = TomorrowApiClient(api_key="k", locations=[(10.0, 20.0)], base_url="http://api", timeout=1)
    fetched_at = pendulum.datetime(2026, 2, 15, 12, 0, tz="UTC")

    records = client.fetch_records("forecast", "endpoint", fetched_at)

    assert isinstance(records, list)
    assert len(records) == 1
    r = records[0]
    assert r["request_type"] == "forecast"
    assert r["lat"] == 10.0
    assert r["lon"] == 20.0
    assert r["fetched_at"] == fetched_at.to_iso8601_string()
    assert r["payload"] == {"hello": "world"}
