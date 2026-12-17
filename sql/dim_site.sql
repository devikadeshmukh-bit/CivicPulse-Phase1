-- Stores site details and service target rules.
-- Grain: One row for each unique site.

CREATE TABLE IF NOT EXISTS dim_site (
    site_id INTEGER PRIMARY KEY,
    site_name VARCHAR NOT NULL UNIQUE,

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

    working_days VARCHAR DEFAULT 'MON-SAT'
);