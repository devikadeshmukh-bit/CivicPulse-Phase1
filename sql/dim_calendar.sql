-- Stores calendar details used for date-based reporting.
-- Grain: One row for each calendar date.

CREATE TABLE IF NOT EXISTS dim_calendar (
    calendar_date DATE PRIMARY KEY,
    week_number INTEGER,
    month_number INTEGER,
    year INTEGER
);
