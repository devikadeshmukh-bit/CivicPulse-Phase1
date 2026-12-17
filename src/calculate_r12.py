from pathlib import Path
import duckdb

project_folder = Path(__file__).resolve().parent.parent
database_path = project_folder / "civicpulse.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

query = """
SELECT
    s.site_name,
    c.category_name,
    COUNT(*) AS completed_requests,
    ROUND(MEDIAN(r.resolution_hours), 2) AS median_hours,
    ROUND(QUANTILE_CONT(r.resolution_hours, 0.90), 2) AS p90_hours

FROM request_measures r

JOIN dim_site s
    ON r.site_id = s.site_id

JOIN dim_category c
    ON r.category_id = c.category_id

WHERE r.resolution_hours IS NOT NULL

GROUP BY
    s.site_name,
    c.category_name

ORDER BY
    s.site_name,
    c.category_name
"""

results = connection.execute(query).fetchall()

print("\nR12: Resolution Time by Site and Category")
print("-" * 95)

print(
    f"{'SITE':25} {'CATEGORY':30} "
    f"{'COMPLETED':12} {'MEDIAN HRS':12} {'P90 HRS':10}"
)

print("-" * 95)

for row in results:
    print(
        f"{str(row[0]):25.25} "
        f"{str(row[1]):30.30} "
        f"{row[2]:12} "
        f"{row[3]:12} "
        f"{row[4]:10}"
    )

total = connection.execute("""
    SELECT COUNT(*)
    FROM request_measures
    WHERE resolution_hours IS NOT NULL
""").fetchone()[0]

print("-" * 95)
print("Total completed requests analysed:", total)

connection.close()