# CivicPulse Phase 1 Report

Prepared by: Simran Singh

## Summary

This report covers the AEFS request data loaded for Phase 1.
A total of 25,422 valid requests are present in the fact table.
No duplicate requests were found in the final fact table.
Personal data is not present in the fact table.

## Data Loading

Monthly AEFS CSV files are loaded by load.py into SQLite.
Valid rows go to the requests table.
Invalid rows go to rejected_rows with a reason code.
Amenity Booking, Visitor Pass and Test rows are excluded,
because they are not complaints.
Every file is checked with: read = loaded + set aside.

## Warehouse

The warehouse has fact, daily summary, rejects and site tables.
Daily summary rows: 155,241
Ended on hold requests (R14): 1,197
Sites: 21
Categories: 18
Site-month rows: 252
Repeat-load test: Passed

## Priority and Contract Status

Category to priority mapping is confirmed in R16.
P1 includes Lift, Flood, Fire Alarm and Power Failure.
P2 includes Plumbing, Electrical and Intercom.
All other categories are P3.

However, contract terms are still pending confirmation.
Allowed hours for P1, P2 and P3 are NULL in R15.
Penalty rate and monthly cap are also NULL.
Status: PENDING_CONTRACT_CONFIRMATION

Because of this, breach in R13 and penalty in R20
cannot be calculated yet. Only counts are ready.
Working hours for four P2/P3 sites are also unconfirmed.

## Issues Found

1. load.py valid category list does not include
Fire Alarm, Flood and No Power in Flat.
These are P1 categories in R16, so such rows
may be rejected as UNKNOWN_CATEGORY.

2. Site names have similar variants, for example
Aravali Heights and Aravali Hts S-57,
Palm Court and Palm Court S-65,
Grove and The Grove. These need cleaning.

3. Handover notes say priority mapping approval
is pending, but R16 says CONFIRMED_CLIENT_MAPPING.
One of these is outdated and needs confirmation.

4. Raw data and rejected rows contain full row data,
so the SQLite file should not be shared publicly.

## Conclusion

Data loading, warehouse tables and counts are ready.
Breach, penalty and working-hours results should
only be reported after contract confirmation.
