from datetime import datetime, time, timedelta
from statistics import median
from math import ceil

def calculate_working_hours(start, end, work_start, work_end, working_days):
    """Calculate elapsed working hours between two timestamps."""

    if isinstance(start, str):
        start = datetime.fromisoformat(start)
    if isinstance(end, str):
        end = datetime.fromisoformat(end)
    if isinstance(work_start, str):
        work_start = time.fromisoformat(work_start)
    if isinstance(work_end, str):
        work_end = time.fromisoformat(work_end)

    if end <= start:
        return 0

    total_hours = 0
    current_date = start.date()

    day_names = {
        "MON": 0, "TUE": 1, "WED": 2,
        "THU": 3, "FRI": 4, "SAT": 5, "SUN": 6
    }

    day_parts = working_days.split("-")
    if len(day_parts) == 2:
        first_day = day_names[day_parts[0].strip().upper()]
        last_day = day_names[day_parts[1].strip().upper()]
        allowed_days = (
            set(range(first_day, last_day + 1))
            if first_day <= last_day
            else set(range(first_day, 7)) | set(range(last_day + 1))
        )
    else:
        allowed_days = {
            day_names[day.strip().upper()]
            for day in working_days.split(",")
            if day.strip().upper() in day_names
        }

    while current_date <= end.date():
        if current_date.weekday() in allowed_days:
            day_start = datetime.combine(current_date, work_start)
            day_end = datetime.combine(current_date, work_end)

            interval_start = max(start, day_start)
            interval_end = min(end, day_end)

            if interval_end > interval_start:
                total_hours += (
                    interval_end - interval_start
                ).total_seconds() / 3600

        current_date += timedelta(days=1)

    return total_hours


def calculate_volume(rows):
    """Calculate total requests, counting each request number only once."""

    request_numbers = {
        row["req_no"]
        for row in rows
        if row.get("req_no")
    }

    return len(request_numbers)


def calculate_median_time_to_close(rows):
    """Calculate the median recorded time to close in hours."""

    closing_times = []

    for row in rows:
        raised = row.get("raised_at")
        completed = row.get("completed_at")

        if raised and completed:
            if isinstance(raised, str):
                raised = datetime.fromisoformat(raised)

            if isinstance(completed, str):
                completed = datetime.fromisoformat(completed)

            hours = (completed - raised).total_seconds() / 3600
            closing_times.append(hours)

    return median(closing_times) if closing_times else 0


def calculate_p90_time_to_close(rows):
    """Calculate the 90th percentile of recorded closing time in hours."""

    closing_times = []

    for row in rows:
        raised = row.get("raised_at")
        completed = row.get("completed_at")

        if raised and completed:
            if isinstance(raised, str):
                raised = datetime.fromisoformat(raised)

            if isinstance(completed, str):
                completed = datetime.fromisoformat(completed)

            hours = (completed - raised).total_seconds() / 3600
            closing_times.append(hours)

    if not closing_times:
        return 0

    closing_times.sort()

    position = ceil(0.90 * len(closing_times)) - 1

    return closing_times[position]

def calculate_open_backlog(rows):
    """Calculate the number of requests still open."""

    return sum(
        1 for row in rows
        if not row.get("completed_at")
    )

def calculate_share_closed_within_allowed_time(rows):
    """Calculate the percentage of closed requests completed within contract time."""

    closed_count = 0
    within_allowed_time = 0

    for row in rows:
        raised = row.get("raised_at")
        completed = row.get("completed_at")

        if not raised or not completed:
            continue

        closed_count += 1

        if isinstance(raised, str):
            raised = datetime.fromisoformat(raised)

        if isinstance(completed, str):
            completed = datetime.fromisoformat(completed)

        priority = str(row.get("priority", "")).upper()

        allowed_time = row.get(f"{priority.lower()}_allowed_hours")

        if allowed_time is None:
            continue

        working_hours_only = (
            priority in ("P2", "P3")
            and row.get("p2_p3_working_hours_only", False)
        )

        if working_hours_only:
            elapsed_hours = calculate_working_hours(
                raised,
                completed,
                row.get("work_start", time(9, 0)),
                row.get("work_end", time(18, 0)),
                row.get("working_days", "MON-SAT")
            )
        else:
            elapsed_hours = (
                completed - raised
            ).total_seconds() / 3600

        if elapsed_hours <= float(allowed_time):
            within_allowed_time += 1

    if closed_count == 0:
        return 0

    return within_allowed_time / closed_count * 100