CivicPulse Release 1.0 – Warehouse and Measures Handover

1. Work Completed

The warehouse and measures module has been developed using DuckDB and SQL.

The validated SQLite database ("AEFS_requests.sqlite3") is used as the source for loading request records into the DuckDB warehouse ("civicpulse.duckdb").

The warehouse contains the following tables:

- fact_requests
- dim_category
- dim_priority
- dim_site
- dim_calendar
- daily_summary
- site_working_hours
- monthly_contract_snapshot

2. Data Privacy

Only approved request fields were transferred into the warehouse.

Personal fields such as resident names, mobile numbers and flat details were not transferred to the fact table.

Entered priority values were not used as final priority classifications.

3. Measures and Staging Views

The following SQL views have been created:

- R12 – Request resolution measures
- R13 – Contract compliance staging
- R14 – On-hold request staging
- R15 – Contract targets staging
- R16 – Category-priority mapping staging
- R20 – Penalty exposure staging

Pending business rules have been kept explicitly marked for client confirmation.

4. Validation Results

Validation| Result
Fact requests| 25,422
Duplicate request numbers| 0
Daily summary records| 155,241
Personal fields in fact table| None
R12 records| 25,422
R13 staging records| 25,422
R14 staging records| 25,422
R15 site records| 21
R16 category records| 18
R20 site-month records| 252

Repeat-load testing was successful. Running the warehouse pipeline again did not increase the fact request count.

5. Pending Client Confirmations

The following items are not finalised:

1. Site-specific allowed response times, penalty rates and monthly caps from individual contracts.
2. Confirmation of the four sites that use 9 AM–6 PM, Monday–Saturday, for P2 and P3 work.
3. Approved category-to-priority mapping.
4. Historical on-hold duration information, if available.

No unconfirmed contract values or category-priority mappings have been guessed.

6. Important Notes

- Requests are assigned to the month in which they were raised.
- P1 requests use clock hours at every site, as clarified by the client.
- Historical monthly statements must retain their applicable contract settings.
- R13 compliance and R20 penalty exposure remain staging outputs until the required business rules are confirmed.

7. Handover Status

Warehouse tables, measures staging views and initial validation have been completed.

Final contract-based calculations remain subject to client confirmation.  

Latest Validation – 17 December 2026

- Fact requests: 25,422
- Duplicate request numbers: 0
- Daily summary records: 155,241
- Site-month combinations: 252
- Personal fields in fact table: None
- R12 measures: 25,422
- R13 compliance staging: 25,422
- R14 on-hold staging: 1,197
- R15 contract targets: 21
- R16 category mapping: 18
- R20 penalty exposure staging: 252

Repeat-load test: Passed. Running the warehouse again did not change record counts.

Pending: Contract confirmation, historical snapshot testing, and final penalty exposure calculations.