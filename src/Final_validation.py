import duckdb
from pathlib import Path

project_folder = Path(__file__).resolve().parent.parent
db_path = project_folder / "civicpulse.duckdb"

connection = duckdb.connect(str(db_path), read_only=True)

print("\n===== CIVICPULSE FINAL VALIDATION =====")

# 1. Fact table count
fact_count = connection.execute("""
    SELECT COUNT(*) FROM fact_requests
""").fetchone()[0]

print("\n1. Fact requests:", fact_count)

# 2. Duplicate request numbers
duplicate_count = connection.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT req_no
        FROM fact_requests
        GROUP BY req_no
        HAVING COUNT(*) > 1
    )
""").fetchone()[0]

print("2. Duplicate request numbers:", duplicate_count)

# 3. Daily summary count
daily_count = connection.execute("""
    SELECT COUNT(*) FROM daily_summary
""").fetchone()[0]

print("3. Daily summary records:", daily_count)

# 4. Monthly statement consistency
monthly_count = connection.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT
            site_id,
            DATE_TRUNC('month', raised_at)::DATE AS statement_month,
            COUNT(*) AS requests
        FROM fact_requests
        GROUP BY 1, 2
    )
""").fetchone()[0]

print("4. Site-month combinations:", monthly_count)

# 5. Personal information check
fact_columns = connection.execute("""
    DESCRIBE fact_requests
""").fetchall()

column_names = [column[0].lower() for column in fact_columns]

personal_fields = ["resident", "mobile", "flat"]
personal_found = [
    field for field in personal_fields
    if field in column_names
]

print("5. Personal fields in fact table:", personal_found)

# 6. Measures and staging views
for view in [
    "request_measures",
    "r13_compliance_staging",
    "r14_on_hold_staging",
    "r15_contract_targets_staging",
    "r16_category_priority_staging",
    "r20_penalty_exposure_staging"
]:
    count = connection.execute(
        f"SELECT COUNT(*) FROM {view}"
    ).fetchone()[0]

    print(f"{view}: {count} records")

connection.close()

print("\n===== VALIDATION COMPLETED =====")
