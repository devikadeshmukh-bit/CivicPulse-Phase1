from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "outputs" / "r2_daily_forecast_base.csv"
OUTPUT = ROOT / "outputs" / "r2_14_day_forecast.csv"

df = pd.read_csv(INPUT, parse_dates=["forecast_date"])
df = df.sort_values(["site_id", "priority_id", "forecast_date"])

last_date = df["forecast_date"].max()
forecast_dates = pd.date_range(
    last_date + pd.Timedelta(days=1),
    periods=14,
    freq="D"
)

# Calculate the verified historical baseline.
df["baseline"] = df.groupby(
    ["site_id", "priority_id"]
)["request_count"].transform(
    lambda s: s.shift(7).rolling(28).mean()
)

latest = df.groupby(
    ["site_id", "priority_id"],
    as_index=False
).tail(1)

records = []

for _, row in latest.iterrows():
    for forecast_date in forecast_dates:
        records.append({
            "forecast_date": forecast_date,
            "site_id": row["site_id"],
            "site_name": row["site_name"],
            "priority_id": row["priority_id"],
            "priority_name": row["priority_name"],
            "category_group": row["category_group"],
            "forecast_requests": row["baseline"]
        })

forecast = pd.DataFrame(records)

forecast["forecast_requests"] = (
    forecast["forecast_requests"].clip(lower=0).round(2)
)

forecast.to_csv(OUTPUT, index=False)

print("14-day forecast created successfully.")
print("Forecast dates:", forecast["forecast_date"].min().date(),
      "to", forecast["forecast_date"].max().date())
print("Forecast rows:", len(forecast))
print("Sites:", forecast["site_id"].nunique())
print("Output:", OUTPUT)
