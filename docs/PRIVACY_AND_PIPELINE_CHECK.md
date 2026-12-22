CivicPulse – Privacy and Pipeline Check

Date: 22 December 2026

1. Personal Data Check

The warehouse fact table was checked for personal fields.

- Personal fields found in "fact_requests": None.
- Resident names, mobile numbers and flat details were not transferred to the warehouse fact table.
- The warehouse reads only request number, dates, category, site and status from the validated SQLite database.

A repository search for "RESIDENT", "MOBILE" and "FLAT" returned references in:

- "docs/design.md" – schema documentation.
- "load.py" and "sql/r16_category_priority.sql" – category wording containing "flat".
- "src/Final_validation.py" – privacy validation logic.
- "src/warehouse.py" and "src/WAREHOUSE_HANDOVER.md" – comments and documentation.

These references are not evidence of personal data values being exposed.

2. Clean Rebuild Check

The old SQLite and DuckDB databases were deleted and rebuilt using:

"python run_pipeline.py"

The pipeline completed successfully.

Validation results:

- Fact requests: 25,422
- Duplicate request numbers: 0
- Daily summary records: 155,241
- Site-month combinations: 252
- Personal fields in fact table: None
- Request measures: 25,422
- R13 compliance staging: 25,422
- R14 on-hold staging: 1,197
- R15 contract targets: 21
- R16 category mapping: 18
- R20 penalty exposure staging: 252

3. Final Status

- Clean database rebuild: PASSED
- Warehouse fact-table privacy check: PASSED
- Repository field-name search: REVIEWED
- Dashboard/output privacy review: PENDING FINAL REVIEW