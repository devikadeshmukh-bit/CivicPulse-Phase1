CREATE TABLE IF NOT EXISTS daily_summary (
    summary_date DATE,
    site_id INTEGER,
    category_id INTEGER,
    opened INTEGER DEFAULT 0,
    closed INTEGER DEFAULT 0,
    open_at_end INTEGER DEFAULT 0,
    PRIMARY KEY (summary_date, site_id, category_id)
);