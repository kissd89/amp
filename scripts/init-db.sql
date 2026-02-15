CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS raw.tomorrow_forecast_raw (
	id BIGSERIAL PRIMARY KEY,
	request_type TEXT NOT NULL,
	lat NUMERIC(8,4) NOT NULL,
	lon NUMERIC(9,4) NOT NULL,
	fetched_at TIMESTAMPTZ NOT NULL,
	source_file TEXT NOT NULL,
	payload JSONB NOT NULL,
	ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS raw.tomorrow_history_raw (
	id BIGSERIAL PRIMARY KEY,
	request_type TEXT NOT NULL,
	lat NUMERIC(8,4) NOT NULL,
	lon NUMERIC(9,4) NOT NULL,
	fetched_at TIMESTAMPTZ NOT NULL,
	source_file TEXT NOT NULL,
	payload JSONB NOT NULL,
	ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_tomorrow_forecast_raw_lat_lon_fetched_at
	ON raw.tomorrow_forecast_raw (lat, lon, fetched_at DESC);

CREATE INDEX IF NOT EXISTS idx_tomorrow_history_raw_lat_lon_fetched_at
	ON raw.tomorrow_history_raw (lat, lon, fetched_at DESC);
