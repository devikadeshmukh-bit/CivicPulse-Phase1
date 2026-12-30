import pandas as pd

f = pd.read_csv("outputs/r2_14_day_forecast.csv", parse_dates=["forecast_date"])

print("Total rows:", len(f))
print("Missing values:", f.isna().sum().sum())
print("Negative forecasts:", (f["forecast_requests"] < 0).sum())
print("Duplicate site-priority-date rows:", f.duplicated(
    ["forecast_date", "site_id", "priority_id"]
).sum())

print("\nRows per site-priority group:")
print(f.groupby(["site_id", "priority_id"]).size().value_counts().sort_index())

print("\nForecast totals by priority:")
print(f.groupby("priority_name")["forecast_requests"].sum().round(2))
