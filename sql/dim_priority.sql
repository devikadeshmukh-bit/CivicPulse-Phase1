-- Stores the different service priority levels.
-- Grain: One row for each unique priority.

CREATE TABLE IF NOT EXISTS dim_priority (
    priority_id INTEGER PRIMARY KEY,
    priority_name VARCHAR NOT NULL UNIQUE
);