SELECT
    r.id AS raw_id,
    r.request_type,
    r.lat,
    r.lon,
    r.fetched_at,
    (hourly_elem->>'time')::timestamptz AS forecast_time,
    (hourly_elem->'values'->>'temperature')::DOUBLE PRECISION AS temperature,
    (hourly_elem->'values'->>'windSpeed')::DOUBLE PRECISION AS wind_speed,
    hourly_elem->'values' AS values
FROM 
    {{ source('raw', 'tomorrow_forecast_raw') }} AS r
CROSS JOIN 
    LATERAL jsonb_array_elements(r.payload->'timelines'->'hourly') AS hourly_elem
