from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

# Check that all 12 monthly source files are present.
csv_files = [
    f for f in ROOT.glob("AEFS_requests_*.csv")
    if f.stem != "AEFS_requests_targets"
]

if len(csv_files) != 12:
    raise SystemExit(
        f"Expected 12 monthly CSV files, found {len(csv_files)}. "
        "Rebuild cancelled; existing databases were not deleted."
    )

# Remove only generated databases and their temporary files.
generated_files = [
    "AEFS_requests.sqlite3",
    "AEFS_requests.sqlite3-wal",
    "AEFS_requests.sqlite3-shm",
    "civicpulse.duckdb",
    "civicpulse.duckdb.wal",
]

for filename in generated_files:
    path = ROOT / filename
    if path.exists():
        path.unlink()
        print(f"Removed old database file: {filename}")

# Run all stages in order. Stop if any stage fails.
steps = [
    ["load.py"],
    ["src/warehouse.py"],
    ["src/Final_validation.py"],
]

for step in steps:
    print(f"\n===== Running {step[0]} =====")
    subprocess.run(
        [sys.executable, *step],
        cwd=ROOT,
        check=True
    )

print("\n===== CIVICPULSE PIPELINE COMPLETED SUCCESSFULLY =====")