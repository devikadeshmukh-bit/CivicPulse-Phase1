-- R14: Requests that ended on hold.
-- Historical hold duration is unavailable.
-- Do not present these records as current backlog.

CREATE OR REPLACE VIEW r14_on_hold_staging AS

SELECT
    req_no,
    site_id,
    category_id,
    raised_at,
    completed_at,
    status,

    UPPER(TRIM(status)) AS normalized_status,

    CASE
        WHEN UPPER(TRIM(status)) = 'ON HOLD'
        THEN TRUE
        ELSE FALSE
    END AS ended_on_hold,

    CAST(NULL AS DOUBLE) AS hold_duration_hours,

    'ENDED_ON_HOLD' AS hold_reporting_category,

    'HISTORICAL_HOLD_DURATION_UNAVAILABLE'
        AS hold_data_status

FROM fact_requests
WHERE UPPER(TRIM(status)) = 'ON HOLD';