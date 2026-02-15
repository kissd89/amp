SELECT
    lat,
    lon,
    forecast_time,
    temperature,
    wind_speed,
    request_type
FROM 
    {{ ref('int_tomorrow_hourly') }}
WHERE 
    forecast_time BETWEEN (now() - INTERVAL '1 day') AND (now() + INTERVAL '5 days')
