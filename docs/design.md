# Design Document 

##Tables

-Raw
REQ_NO, RAISED_ON, COMPLETED_ON, CATEGORY, SITE, SOURCE, FLAT, PRIORITY

-Rejects
source_file, REQ_NO, reason_code

-Run log
source_file, rows read, rows loaded, rows rejected and reason for rejection, duration of run

-Fact
Single fact record for each request. req_no, raised at, completed at, category, site, status and priority.

-Dimensions
Category and priority look-up table.

-Site
site, allowed time, penalty rate, monthly limit and whether working hours only.

-Calendar
date and week and month.

-Daily
One record per day for each site and category. date, site, category, open, close and open at end.

Resident names and mobile numbers are only present in raw tables and are never transferred to other tables.

## Reasons for rejecting records

DUPLICATE_REQ – request number appears more than once.

TEST_ROW – category is TEST so is not a request.

NOT_A_REQUEST – relates to booking of an amenity or visitor’s pass.

BAD_DATE – date is unreadable.

CLOSED_BEFORE_RAISED – completion date is before raising date.

UNKNOWN_CATEGORY – category is not on the permitted list.

UNKNOWN_SITE – site is not recognised.

Note – For each file the number of rows read will equal the sum of those loaded and those rejected.
