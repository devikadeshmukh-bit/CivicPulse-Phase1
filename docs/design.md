# Design Document 

##Tables
- raw: the files as received, never changed.
  Columns: REQ_NO, RAISED_ON, COMPLETED_ON,
  CATEGORY, SITE, STATUS, SOURCE, FLAT, PRIORITY
- rejects: rows set aside with a reason.
  Columns: source_file, REQ_NO, reason_code
- run_log: one row per file loaded.
  Columns: source_file, rows_read, rows_loaded,
  rows_set_aside, time_taken
- fact: one clean row per request.
  Columns: req_no, raised_at, completed_at,
  category, site, status, priority 
- dimensions: lookup tables.
- category: category, priority
- site: site, time_allowed, penalty_rate,
  monthly_cap, working_hours_only
- calender: date, week, month
- daily: one row per day, site and category.
  Columns: date, site, category, opened, closed,     open_at_end


  ## Reason codes
  - DUPLICATE_REQ: same request number logged twice.
  - TEST_ROW: category says TEST, so it is not a request.
  - NOT_A_REQUEST: amenity booking or visitor pass.
  - BAD_DATE: the date cannot be read.
  - CLOSED_BEFORE_RAISED: completed time is earlier than raised time.
  - UNKNOWN_CATEGORY: category is not in the known list.
  - UNKNOWN_SITE: site is not recognised.
 
Rule : for every file, rows read = rows loaded + rows set aside. 
