-- Stores the service categories used in requests.
-- Grain: One row for each unique category.

CREATE TABLE IF NOT EXISTS dim_category (
    category_id INTEGER PRIMARY KEY,
    category_name VARCHAR NOT NULL UNIQUE
);