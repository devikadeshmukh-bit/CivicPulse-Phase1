-- Stores site details and their service target rules.
-- Grain: One row for each unique site.

CREATE TABLE IF NOT EXISTS dim_site (
    site_id INTEGER PRIMARY KEY,
    site_name VARCHAR NOT NULL UNIQUE,
    allowed_time DOUBLE,
    penalty_rate DOUBLE,
    monthly_limit DOUBLE,
    working_hours_only BOOLEAN
);