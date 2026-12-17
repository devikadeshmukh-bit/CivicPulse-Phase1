-- R20: Monthly penalty exposure staging.
-- Contract calculations remain pending until confirmed.
-- Historical monthly settings are joined by statement month.

CREATE OR REPLACE VIEW r20_penalty_exposure_staging AS

SELECT
    f.site_id,
    s.site_name,

    DATE_TRUNC('month', f.raised_at)::DATE
        AS statement_month,

    COUNT(*) AS total_requests,

    COUNT(*) FILTER (
        WHERE f.completed_at IS NOT NULL
    ) AS completed_requests,

    COUNT(*) FILTER (
        WHERE f.priority_id = 1
    ) AS p1_requests,

    COUNT(*) FILTER (
        WHERE f.priority_id = 2
    ) AS p2_requests,

    COUNT(*) FILTER (
        WHERE f.priority_id = 3
    ) AS p3_requests,

    COUNT(*) FILTER (
        WHERE UPPER(TRIM(f.status)) = 'ON HOLD'
    ) AS ended_on_hold_requests,

    m.p1_allowed_hours,
    m.p2_allowed_hours,
    m.p3_allowed_hours,

    m.p1_penalty_rate,
    m.p2_penalty_rate,
    m.p3_penalty_rate,

    m.monthly_cap,
    m.snapshot_status,

    CAST(NULL AS DOUBLE) AS gross_penalty_exposure,
    CAST(NULL AS DOUBLE) AS capped_penalty_exposure,

    'PENDING_CONTRACT_CONFIRMATION'
        AS calculation_status

FROM fact_requests f

LEFT JOIN dim_site s
    ON f.site_id = s.site_id

LEFT JOIN monthly_contract_snapshot m
    ON f.site_id = m.site_id
    AND DATE_TRUNC('month', f.raised_at)::DATE
        = m.statement_month

GROUP BY
    f.site_id,
    s.site_name,
    DATE_TRUNC('month', f.raised_at)::DATE,

    m.p1_allowed_hours,
    m.p2_allowed_hours,
    m.p3_allowed_hours,

    m.p1_penalty_rate,
    m.p2_penalty_rate,
    m.p3_penalty_rate,

    m.monthly_cap,
    m.snapshot_status;