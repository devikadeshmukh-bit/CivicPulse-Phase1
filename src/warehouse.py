from pathlib import Path
import sqlite3
from datetime import datetime
from importlib import import_module

try:
    duckdb = import_module("duckdb")
except ImportError as exc:
    raise ImportError(
        "DuckDB is required to run this warehouse script. "
        "Install it with: pip install duckdb"
    ) from exc


# 1. PROJECT PATHS

project_folder = Path(__file__).resolve().parent.parent
sql_folder = project_folder / "sql"

duckdb_path = project_folder / "civicpulse.duckdb"
sqlite_path = project_folder / "AEFS_requests.sqlite3"

if not sqlite_path.exists():
    raise FileNotFoundError(f"Database not found: {sqlite_path}")


# 2. CREATE DUCKDB TABLES

connection = duckdb.connect(str(duckdb_path))

sql_files = [
    "dim_category.sql",
    "dim_priority.sql",
    "dim_site.sql",
    "site_working_hours.sql",
    "monthly_contract_snapshot.sql",
    "dim_calendar.sql",
    "populate_dim_calendar.sql",
    "fact_requests.sql",
    "daily_summary.sql",
    "request_measures.sql",
    "r13_compliance.sql",
    "r14_on_hold.sql",
    "r15_contract_targets.sql",
    "r20_penalty_exposure.sql",
]

for file_name in sql_files:
    file_path = sql_folder / file_name

    if not file_path.exists():
        raise FileNotFoundError(f"Missing SQL file: {file_path}")

    print(f"Running {file_name}...")
    connection.execute(file_path.read_text(encoding="utf-8"))

# 3. READ VALIDATED REQUESTS
# Personal information is deliberately excluded.

sqlite_connection = sqlite3.connect(str(sqlite_path))
sqlite_connection.row_factory = sqlite3.Row

requests = sqlite_connection.execute("""
    SELECT
        REQ_NO,
        RAISED_ON,
        COMPLETED_ON,
        CATEGORY,
        SITE,
        STATUS
    FROM requests
""").fetchall()

print(f"Validated requests found: {len(requests)}")


# 4. POPULATE CATEGORY DIMENSION

categories = sorted({
    row["CATEGORY"]
    for row in requests
    if row["CATEGORY"] is not None
})

next_id = connection.execute("""
    SELECT COALESCE(MAX(category_id), 0) + 1
    FROM dim_category
""").fetchone()[0]

connection.executemany("""
    INSERT INTO dim_category (category_id, category_name)
    VALUES (?, ?)
    ON CONFLICT DO NOTHING
""", [
    (next_id + i, name)
    for i, name in enumerate(categories)
])

category_map = dict(connection.execute("""
    SELECT category_name, category_id
    FROM dim_category
""").fetchall())


# 5. POPULATE PRIORITY DIMENSION
# These are priority labels, not category mappings.

connection.executemany("""
    INSERT INTO dim_priority (priority_id, priority_name)
    VALUES (?, ?)
    ON CONFLICT DO NOTHING
""", [
    (1, "P1"),
    (2, "P2"),
    (3, "P3"),
])


# 6. POPULATE SITE DIMENSION
# Contract values are not being assumed.

sites = sorted({
    row["SITE"]
    for row in requests
    if row["SITE"] is not None
})

next_id = connection.execute("""
    SELECT COALESCE(MAX(site_id), 0) + 1
    FROM dim_site
""").fetchone()[0]

connection.executemany("""
    INSERT INTO dim_site (
        site_id,
        site_name
    )
    VALUES (?, ?)
    ON CONFLICT DO NOTHING
""", [
    (next_id + i, name)
    for i, name in enumerate(sites)
])

site_map = dict(connection.execute("""
    SELECT site_name, site_id
    FROM dim_site
""").fetchall())


# 7. CONVERT DATE VALUES

date_formats = (
    "%d-%m-%Y %H:%M",
    "%d/%m/%y %I:%M %p",
)


def parse_datetime(value):
    if value is None or not str(value).strip():
        return None

    value = str(value).strip()

    try:
        return datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )
    except ValueError:
        pass

    for date_format in date_formats:
        try:
            return datetime.strptime(value, date_format)
        except ValueError:
            pass

    raise ValueError(f"Invalid date value: {value}")


# 8. TRANSFER REQUESTS INTO FACT TABLE
# No resident names, mobile numbers, flat numbers,
# source fields or entered priority values are copied.

fact_rows = []

for row in requests:
    category = row["CATEGORY"]
    site = row["SITE"]

    if category not in category_map:
        raise ValueError(f"Unknown category: {category}")

    if site not in site_map:
        raise ValueError(f"Unknown site: {site}")

    fact_rows.append((
        row["REQ_NO"],
        parse_datetime(row["RAISED_ON"]),
        parse_datetime(row["COMPLETED_ON"]),
        category_map[category],
        site_map[site],
        row["STATUS"],
        None
    ))

connection.executemany("""
    INSERT INTO fact_requests (
        req_no,
        raised_at,
        completed_at,
        category_id,
        site_id,
        status,
        priority_id
    )
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT DO NOTHING
""", fact_rows)

# Apply approved category-to-priority mapping AFTER loading requests.
connection.execute(
    (sql_folder / "r16_category_priority.sql").read_text(encoding="utf-8")
)

print("Category-to-priority mapping applied.")

# 9. POPULATE DAILY SUMMARY

# Refresh the summary every time the warehouse is rebuilt.
connection.execute("DELETE FROM daily_summary")

connection.execute("""
    INSERT INTO daily_summary (
        summary_date,
        site_id,
        category_id,
        opened,
        closed,
        open_at_end
    )

    WITH date_bounds AS (
        SELECT
            MIN(raised_at)::DATE AS start_date,
            GREATEST(
                MAX(raised_at)::DATE,
                MAX(completed_at)::DATE
            ) AS end_date
        FROM fact_requests
    ),

    calendar_days AS (
        SELECT
            CAST(generate_series AS DATE) AS summary_date
        FROM date_bounds,
        generate_series(
            start_date,
            end_date,
            INTERVAL 1 DAY
        )
    ),

    site_categories AS (
        SELECT DISTINCT
            site_id,
            category_id
        FROM fact_requests
    ),

    daily_grid AS (
        SELECT
            d.summary_date,
            s.site_id,
            s.category_id
        FROM calendar_days d
        CROSS JOIN site_categories s
    ),

    daily_activity AS (
        SELECT
            g.summary_date,
            g.site_id,
            g.category_id,

            COUNT(r.req_no) FILTER (
                WHERE r.raised_at::DATE = g.summary_date
            ) AS opened,

            COUNT(r.req_no) FILTER (
                WHERE r.completed_at::DATE = g.summary_date
            ) AS closed

        FROM daily_grid g

        LEFT JOIN fact_requests r
            ON r.site_id = g.site_id
            AND r.category_id = g.category_id
            AND (
                r.raised_at::DATE = g.summary_date
                OR r.completed_at::DATE = g.summary_date
            )

        GROUP BY
            g.summary_date,
            g.site_id,
            g.category_id
    )

    SELECT
        summary_date,
        site_id,
        category_id,
        opened,
        closed,

        SUM(opened - closed) OVER (
            PARTITION BY site_id, category_id
            ORDER BY summary_date
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS open_at_end

    FROM daily_activity
""")

print("Daily summary populated successfully.")


# 9. VERIFY TABLE COUNTS

print("\nData transfer completed.")

for table in [
    "dim_category",
    "dim_priority",
    "dim_site",
    "dim_calendar",
    "fact_requests",
    "daily_summary",
]:
    count = connection.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count} records")

print("\nPriority mapping remains unassigned.")
print("Contract figures remain unconfirmed.")
print("Personal information was not transferred.")


# 10. CLOSE DATABASE CONNECTIONS

sqlite_connection.close()
connection.close()
