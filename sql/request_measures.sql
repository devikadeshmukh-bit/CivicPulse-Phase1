-- CivicPulse: Request-level service measures
-- R12: Resolution time in hours
-- Contract-based calculations are not included here.

CREATE OR REPLACE VIEW request_measures AS

SELECT
    req_no,
    site_id,
    category_id,
    priority_id,
    raised_at,
    completed_at,
    status,

    CASE
        WHEN completed_at IS NOT NULL
         AND raised_at IS NOT NULL
         AND completed_at >= raised_at
        THEN
            DATE_DIFF('second', raised_at, completed_at) / 3600.0
        ELSE NULL
    END AS resolution_hours

FROM fact_requests;