WITH ranked AS (
    SELECT
        lat,
        lon,
        forecast_time,
        temperature,
        wind_speed,
        ROW_NUMBER() OVER (
            PARTITION BY lat, lon
            ORDER BY fetched_at DESC, forecast_time DESC
        ) AS rn
    FROM 
        {{ ref('stg_history') }}
)

SELECT
    lat,
    lon,
    forecast_time AS latest_time,
    temperature,
    wind_speed
FROM 
    ranked
WHERE 
    rn = 1
