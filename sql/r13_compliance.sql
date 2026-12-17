-- R13: Contract compliance staging
-- Priority is derived from the approved category mapping.
-- Compliance remains pending until site contract terms are confirmed.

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

    s.allowed_time,
    s.penalty_rate,
    s.monthly_limit,
    s.working_hours_only,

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