-- Stores one record for each validated service request.
-- Grain: One row per unique request number.

CREATE TABLE IF NOT EXISTS fact_requests (
    req_no VARCHAR PRIMARY KEY,
    raised_at TIMESTAMP,
    completed_at TIMESTAMP,
    category_id INTEGER,
    site_id INTEGER,
    status VARCHAR,
    priority_id INTEGER
);