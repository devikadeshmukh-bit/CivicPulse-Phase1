from pathlib import Path
import duckdb

# Find the project folders
project_folder = Path(__file__).resolve().parent.parent
sql_folder = project_folder / "sql"

# Create the DuckDB database
database_path = project_folder / "civicpulse.duckdb"
connection = duckdb.connect(str(database_path))

# Run each SQL file in the correct order
sql_files = [
    "dim_category.sql",
    "dim_priority.sql",
    "dim_site.sql",
    "dim_calendar.sql",
    "fact_requests.sql",
    "daily_summary.sql"
]

for file_name in sql_files:
    file_path = sql_folder / file_name

    print(f"Running {file_name}...")

    sql_code = file_path.read_text(encoding="utf-8")
    connection.execute(sql_code)

# Check which tables were created
tables = connection.execute("""
    SHOW TABLES
""").fetchall()

print("\nTables created successfully:")
for table in tables:
    print(table[0])

    # Check how many records are present in each table

tables = [
    "dim_category",
    "dim_priority",
    "dim_site",
    "dim_calendar",
    "fact_requests",
    "daily_summary"
]

print("\nTable record counts:")

for table in tables:
    count = connection.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count} records")
 

connection.close()