WITH forecasts AS (
    SELECT 
        *
    FROM 
        {{ ref('stg_forecasts') }}
),

history AS (
    SELECT 
        *
    FROM 
        {{ ref('stg_history') }}
)

SELECT 
    * 
FROM 
    forecasts

UNION ALL

SELECT 
    * 
FROM 
    history
    
