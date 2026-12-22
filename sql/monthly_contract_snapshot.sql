-- Historical monthly contract snapshots.
-- One record per site and statement month.
-- Contract values remain pending until confirmed.
-- Existing historical snapshots must never be overwritten.

CREATE TABLE IF NOT EXISTS monthly_contract_snapshot (
    site_id INTEGER NOT NULL,
    statement_month DATE NOT NULL,

    p1_allowed_hours DOUBLE,
    p2_allowed_hours DOUBLE,
    p3_allowed_hours DOUBLE,

    p1_penalty_rate DOUBLE,
    p2_penalty_rate DOUBLE,
    p3_penalty_rate DOUBLE,

    monthly_cap DOUBLE,

    p2_p3_working_hours_only BOOLEAN DEFAULT FALSE,
    work_start TIME DEFAULT TIME '09:00:00',
    work_end TIME DEFAULT TIME '18:00:00',
    working_days VARCHAR DEFAULT 'MON-SAT',

    snapshot_status VARCHAR DEFAULT 'PENDING_CONTRACT_CONFIRMATION',

    PRIMARY KEY (site_id, statement_month)
);