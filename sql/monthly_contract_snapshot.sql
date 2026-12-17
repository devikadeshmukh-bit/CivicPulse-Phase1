-- Historical monthly contract settings.
-- One record per site and statement month.
-- Existing records must be preserved.

CREATE TABLE IF NOT EXISTS monthly_contract_snapshot (
    site_id INTEGER,
    statement_month DATE,

    p1_allowed_hours DOUBLE,
    p2_allowed_hours DOUBLE,
    p3_allowed_hours DOUBLE,

    p1_penalty_rate DOUBLE,
    p2_penalty_rate DOUBLE,
    p3_penalty_rate DOUBLE,

    monthly_cap DOUBLE,

    p2_p3_working_hours_only BOOLEAN,
    work_start TIME,
    work_end TIME,
    working_days VARCHAR,

    snapshot_status VARCHAR
);