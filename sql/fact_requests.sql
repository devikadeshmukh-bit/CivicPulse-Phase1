CREATE TABLE IF NOT EXISTS fact_requests (
    req_no VARCHAR PRIMARY KEY,
    raised_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    category_id INTEGER,
    site_id INTEGER,
    status VARCHAR,
    priority_id INTEGER
);