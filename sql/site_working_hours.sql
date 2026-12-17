-- Site-specific working-hours configuration.
-- The four P2/P3 sites remain unconfirmed until client approval.

CREATE TABLE IF NOT EXISTS site_working_hours (
    site_id INTEGER,
    effective_from DATE,
    effective_to DATE,

    p2_p3_working_hours_only BOOLEAN,

    work_start TIME,
    work_end TIME,
    working_days VARCHAR
);