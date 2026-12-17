-- R15: Site-specific contract targets.
-- Contract values remain pending until client confirmation.
-- Do not use unconfirmed values for penalty calculations.

CREATE OR REPLACE VIEW r15_contract_targets_staging AS

SELECT
    s.site_id,
    s.site_name,

    CAST(NULL AS DOUBLE) AS p1_allowed_hours,
    CAST(NULL AS DOUBLE) AS p2_allowed_hours,
    CAST(NULL AS DOUBLE) AS p3_allowed_hours,

    CAST(NULL AS DOUBLE) AS p1_penalty_rate,
    CAST(NULL AS DOUBLE) AS p2_penalty_rate,
    CAST(NULL AS DOUBLE) AS p3_penalty_rate,

    CAST(NULL AS DOUBLE) AS monthly_cap,

    CAST(NULL AS DATE) AS effective_from,
    CAST(NULL AS DATE) AS effective_to,

    CAST(NULL AS BOOLEAN) AS p2_p3_working_hours_only,

    'PENDING_CONTRACT_CONFIRMATION' AS contract_status

FROM dim_site s;