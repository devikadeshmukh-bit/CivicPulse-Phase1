import csv
import json
import sqlite3
from collections import Counter
from datetime import datetime
from pathlib import Path
from time import perf_counter


folder = Path(__file__).parent
csv_files = sorted(folder.glob("AEFS_requests_*.csv"))
database_file = folder / "AEFS_requests.sqlite3"
valid_categories = {
    "carpentry",
    "electrical",
    "electrical - no power in flat",
    "intercom",
    "lift",
    "lift not working",
    "lift stuck",
    "mcb tripping",
    "painting",
    "pest control",
    "plumbing",
    "plumbing - leakage",
    "power failure",
    "seepage",
    "tap leak",
}
valid_sites = {
    "aravali heights",
    "aravali hts s-57",
    "cedar crest",
    "emerald enclave",
    "green meadows",
    "grove",
    "lake vista",
    "manesar hills",
    "maple residency",
    "orchid gardens",
    "palm court",
    "palm court s-65",
    "ridge view",
    "silver oaks",
    "suncity arcade",
    "the grove",
    "tulip terrace",
}
excluded_categories = {
    "amenity booking": "EXCLUDED_AMENITY_BOOKING",
    "visitor pass": "EXCLUDED_VISITOR_PASS",
}
date_formats = ("%d-%m-%Y %H:%M", "%d/%m/%y %I:%M %p")

if not csv_files:
    raise FileNotFoundError(f"No monthly CSV files found in {folder}")

with csv_files[0].open(newline="", encoding="utf-8-sig") as file:
    fieldnames = next(csv.reader(file), None)

required_fields = {
    "REQ_NO",
    "CATEGORY",
    "SITE",
    "RAISED_ON",
    "COMPLETED_ON",
}
if not fieldnames or not required_fields.issubset(fieldnames):
    raise ValueError(
        f"{csv_files[0].name} must contain columns: "
        + ", ".join(sorted(required_fields))
    )

for csv_file in csv_files:
    with csv_file.open(newline="", encoding="utf-8-sig") as file:
        if next(csv.reader(file), None) != fieldnames:
            raise ValueError(
                f"{csv_file.name} has different columns from "
                f"{csv_files[0].name}"
            )


def quote_identifier(identifier):
    return '"' + identifier.replace('"', '""') + '"'


def parse_datetime(value):
    text = (value or "").strip()
    if not text:
        return None

    try:
        return datetime.fromisoformat(text)
    except ValueError:
        pass

    for date_format in date_formats:
        try:
            return datetime.strptime(text, date_format)
        except ValueError:
            pass

    return None


def save_set_aside(
    connection,
    run_id,
    csv_file,
    row_number,
    row,
    reason_codes,
    reasons,
    disposition,
):
    reason_codes = list(dict.fromkeys(reason_codes))
    connection.execute(
        """
        INSERT INTO rejected_rows (
            run_id, file_name, row_number, reason_code,
            disposition, reason, row_data
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            run_id,
            csv_file.name,
            row_number,
            ",".join(reason_codes),
            disposition,
            "; ".join(reasons),
            json.dumps(row, ensure_ascii=False),
        ),
    )


columns = ", ".join(
    f"{quote_identifier(name)} TEXT"
    + (" PRIMARY KEY" if name == "REQ_NO" else "")
    for name in fieldnames
)
column_names = ", ".join(quote_identifier(name) for name in fieldnames)
placeholders = ", ".join("?" for _ in fieldnames)
insert_sql = (
    f"INSERT OR IGNORE INTO requests ({column_names}) "
    f"VALUES ({placeholders})"
)

total_read = 0
total_loaded = 0
total_rejected = 0
total_excluded = 0
total_set_aside = 0

with sqlite3.connect(database_file) as connection:
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute(f"CREATE TABLE IF NOT EXISTS requests ({columns})")
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS run_log (
            run_id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            total_rows_read INTEGER NOT NULL,
            rows_loaded INTEGER NOT NULL,
            rows_rejected INTEGER NOT NULL,
            rows_excluded INTEGER NOT NULL DEFAULT 0,
            rows_set_aside INTEGER NOT NULL DEFAULT 0,
            time_taken_seconds REAL NOT NULL,
            loaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS rejected_rows (
            reject_id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER NOT NULL,
            file_name TEXT NOT NULL,
            row_number INTEGER NOT NULL,
            reason_code TEXT NOT NULL,
            disposition TEXT NOT NULL,
            reason TEXT NOT NULL,
            row_data TEXT NOT NULL,
            FOREIGN KEY (run_id) REFERENCES run_log(run_id)
        )
        """
    )

    run_log_columns = {
        row[1] for row in connection.execute("PRAGMA table_info(run_log)")
    }
    if "rows_excluded" not in run_log_columns:
        connection.execute(
            "ALTER TABLE run_log ADD COLUMN rows_excluded "
            "INTEGER NOT NULL DEFAULT 0"
        )
    if "rows_set_aside" not in run_log_columns:
        connection.execute(
            "ALTER TABLE run_log ADD COLUMN rows_set_aside "
            "INTEGER NOT NULL DEFAULT 0"
        )
        connection.execute(
            "UPDATE run_log SET rows_set_aside = rows_rejected"
        )

    rejected_rows_columns = {
        row[1] for row in connection.execute("PRAGMA table_info(rejected_rows)")
    }
    if "reason_code" not in rejected_rows_columns:
        connection.execute(
            "ALTER TABLE rejected_rows ADD COLUMN reason_code "
            "TEXT NOT NULL DEFAULT 'LEGACY_REASON'"
        )
        connection.execute(
            """UPDATE rejected_rows
            SET reason_code = 'DUPLICATE_REQUEST_ID'
            WHERE reason = 'Duplicate REQ_NO already exists'"""
        )
    if "disposition" not in rejected_rows_columns:
        connection.execute(
            "ALTER TABLE rejected_rows ADD COLUMN disposition "
            "TEXT NOT NULL DEFAULT 'REJECTED'"
        )

    site_column = quote_identifier("SITE")
    connection.execute(
        f"""UPDATE requests
        SET {site_column} = 'Unallocated'
        WHERE {site_column} IS NULL OR TRIM({site_column}) = ''"""
    )

    valid_ids_this_run = set()
    for csv_file in csv_files:
        started = perf_counter()
        rows_read = 0
        rows_loaded = 0
        rows_rejected = 0
        rows_excluded = 0
        rejection_reasons = Counter()

        with csv_file.open(newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO run_log (
                        file_name,
                        total_rows_read,
                        rows_loaded,
                        rows_rejected,
                        rows_excluded,
                        rows_set_aside,
                        time_taken_seconds
                    ) VALUES (?, 0, 0, 0, 0, 0, 0)
                    """,
                    (csv_file.name,),
                )
                run_id = cursor.lastrowid

                for row in reader:
                    rows_read += 1
                    row_number = rows_read
                    original_row = row.copy()
                    request_id = row.get("REQ_NO")
                    row_id = request_id.strip() if request_id else ""
                    reason_codes = []
                    reasons = []

                    if None in row:
                        reason_codes.append("MALFORMED_ROW")
                        reasons.append("Row has extra fields beyond the CSV header")

                    missing_fields = [
                        name for name in fieldnames if row[name] is None
                    ]
                    if missing_fields:
                        reason_codes.append("MALFORMED_ROW")
                        reasons.append(
                            "Row is missing value(s) for: "
                            + ", ".join(missing_fields)
                        )

                    if not row_id:
                        reason_codes.append("MISSING_REQ_NO")
                        reasons.append("REQ_NO is empty")

                    if reason_codes:
                        rows_rejected += 1
                        for code in set(reason_codes):
                            rejection_reasons[code] += 1
                        save_set_aside(
                            connection,
                            run_id,
                            csv_file,
                            row_number,
                            original_row,
                            reason_codes,
                            reasons,
                            "REJECTED",
                        )
                        continue

                    category = (row.get("CATEGORY") or "").strip().casefold()
                    if category == "test" or category in excluded_categories:
                        reason_code = (
                            "TEST_ROW"
                            if category == "test"
                            else excluded_categories[category]
                        )
                        reason = (
                            "Test record excluded"
                            if category == "test"
                            else f"{row['CATEGORY']} excluded from complaints"
                        )
                        rows_excluded += 1
                        rejection_reasons[reason_code] += 1
                        if row_id not in valid_ids_this_run:
                            connection.execute(
                                f"DELETE FROM requests WHERE "
                                f"{quote_identifier('REQ_NO')} = ?",
                                (row_id,),
                            )
                        save_set_aside(
                            connection,
                            run_id,
                            csv_file,
                            row_number,
                            original_row,
                            [reason_code],
                            [reason],
                            "EXCLUDED",
                        )
                        continue

                    category_value = (row.get("CATEGORY") or "").strip()
                    if category.casefold() not in valid_categories:
                        reason_codes.append("UNKNOWN_CATEGORY")
                        reasons.append(
                            f"Category is not in the approved list: "
                            f"{category_value!r}"
                        )

                    site_value = (row.get("SITE") or "").strip()
                    if site_value and site_value.casefold() not in valid_sites:
                        reason_codes.append("UNKNOWN_SITE")
                        reasons.append(
                            f"Site is not in the approved list: {site_value!r}"
                        )

                    raised_value = row.get("RAISED_ON")
                    completed_value = row.get("COMPLETED_ON")
                    raised_on = parse_datetime(raised_value)
                    completed_on = parse_datetime(completed_value)
                    if (
                        raised_on is None
                        or (
                            (completed_value or "").strip()
                            and completed_on is None
                        )
                    ):
                        reason_codes.append("INVALID_DATE")
                        reasons.append(
                            "Raised date or non-empty completion date is invalid"
                        )
                    elif completed_on and completed_on < raised_on:
                        reason_codes.append("COMPLETED_BEFORE_RAISED")
                        reasons.append(
                            "Completion date/time is before the raised date/time"
                        )

                    if reason_codes:
                        rows_rejected += 1
                        for code in set(reason_codes):
                            rejection_reasons[code] += 1
                        if row_id not in valid_ids_this_run:
                            connection.execute(
                                f"DELETE FROM requests WHERE "
                                f"{quote_identifier('REQ_NO')} = ?",
                                (row_id,),
                            )
                        save_set_aside(
                            connection,
                            run_id,
                            csv_file,
                            row_number,
                            original_row,
                            reason_codes,
                            reasons,
                            "REJECTED",
                        )
                        continue

                    row["REQ_NO"] = row_id
                    if not site_value:
                        row["SITE"] = "Unallocated"
                    valid_ids_this_run.add(row_id)
                    values = [row[name] for name in fieldnames]
                    cursor = connection.execute(insert_sql, values)
                    if cursor.rowcount == 1:
                        rows_loaded += 1
                    else:
                        rows_rejected += 1
                        reason_code = "DUPLICATE_REQUEST_ID"
                        rejection_reasons[reason_code] += 1
                        save_set_aside(
                            connection,
                            run_id,
                            csv_file,
                            row_number,
                            original_row,
                            [reason_code],
                            [f"REQ_NO {row_id!r} is already loaded"],
                            "REJECTED",
                        )

                rows_set_aside = rows_rejected + rows_excluded
                if rows_read != rows_loaded + rows_set_aside:
                    raise RuntimeError(
                        f"Row balance failed for {csv_file.name}: "
                        f"{rows_read} read != {rows_loaded} loaded + "
                        f"{rows_set_aside} set aside"
                    )

                elapsed = perf_counter() - started
                connection.execute(
                    """UPDATE run_log
                    SET total_rows_read = ?,
                        rows_loaded = ?,
                        rows_rejected = ?,
                        rows_excluded = ?,
                        rows_set_aside = ?,
                        time_taken_seconds = ?
                    WHERE run_id = ?""",
                    (
                        rows_read,
                        rows_loaded,
                        rows_rejected,
                        rows_excluded,
                        rows_set_aside,
                        elapsed,
                        run_id,
                    ),
                )

        total_read += rows_read
        total_loaded += rows_loaded
        total_rejected += rows_rejected
        total_excluded += rows_excluded
        total_set_aside += rows_set_aside
        print(
            f"Run {run_id} - {csv_file.name}: read={rows_read}, "
            f"loaded={rows_loaded}, rejected={rows_rejected}, "
            f"excluded={rows_excluded}, set_aside={rows_set_aside}, "
            f"time={elapsed:.3f}s"
        )
        for reason, count in rejection_reasons.items():
            print(f"  {reason}: {count}")

if total_read != total_loaded + total_set_aside:
    raise RuntimeError(
        f"Total row balance failed: {total_read} read != "
        f"{total_loaded} loaded + {total_set_aside} set aside"
    )

print(f"Total rows rejected: {total_rejected}")
print(f"Total rows excluded: {total_excluded}")
print(
    f"Total: read={total_read}, loaded={total_loaded}, "
    f"set_aside={total_set_aside}"
)
print(f"Database and Run Log saved in: {database_file}")
