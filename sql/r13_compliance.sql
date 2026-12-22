-- R13: Contract compliance staging
-- Contract values remain pending until confirmed.

CREATE OR REPLACE VIEW r13_compliance_staging AS

SELECT
    r.req_no,
    r.site_id,
    s.site_name,
    r.category_id,
    c.category_name,
    r.priority_id,
    p.priority_name,
    r.raised_at,
    r.completed_at,
    r.resolution_hours,

    CASE
        WHEN r.priority_id = 1 THEN s.p1_allowed_hours
        WHEN r.priority_id = 2 THEN s.p2_allowed_hours
        WHEN r.priority_id = 3 THEN s.p3_allowed_hours
        ELSE NULL
    END AS allowed_time,

    CASE
        WHEN r.priority_id = 1 THEN s.p1_penalty_rate
        WHEN r.priority_id = 2 THEN s.p2_penalty_rate
        WHEN r.priority_id = 3 THEN s.p3_penalty_rate
        ELSE NULL
    END AS penalty_rate,

    s.monthly_cap AS monthly_limit,

    CASE
        WHEN r.priority_id = 1 THEN FALSE
        ELSE COALESCE(s.p2_p3_working_hours_only, FALSE)
    END AS working_hours_only,

    CASE
        WHEN r.completed_at IS NULL THEN 'NOT_COMPLETED'
        ELSE 'PENDING_CONTRACT_VALIDATION'
    END AS compliance_status,

    CAST(NULL AS BOOLEAN) AS within_contract_time

FROM request_measures r
LEFT JOIN dim_site s
    ON r.site_id = s.site_id
LEFT JOIN dim_category c
    ON r.category_id = c.category_id
LEFT JOIN dim_priority p
    ON r.priority_id = p.priority_id;