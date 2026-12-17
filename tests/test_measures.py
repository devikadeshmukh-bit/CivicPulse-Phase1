from src.measures import (
    calculate_volume,
    calculate_median_time_to_close,
    calculate_p90_time_to_close,
    calculate_open_backlog,
    calculate_share_closed_within_allowed_time,
)

rows = [
    {"req_no": "R1", "raised_at": "2026-01-01T09:00:00", "completed_at": "2026-01-01T10:00:00"},
    {"req_no": "R2", "raised_at": "2026-01-01T09:00:00", "completed_at": "2026-01-01T11:00:00"},
    {"req_no": "R3", "raised_at": "2026-01-01T09:00:00", "completed_at": "2026-01-01T13:00:00"},
    {"req_no": "R4", "raised_at": "2026-01-01T09:00:00", "completed_at": "2026-01-01T15:00:00"},
    {"req_no": "R5", "raised_at": "2026-01-01T09:00:00", "completed_at": None},
]


def test_calculate_volume():
    assert calculate_volume(rows + [rows[0]]) == 5


def test_calculate_median_time_to_close():
    assert calculate_median_time_to_close(rows) == 3


def test_calculate_p90_time_to_close():
    assert calculate_p90_time_to_close(rows) == 6


def test_calculate_open_backlog():
    assert calculate_open_backlog(rows) == 1


def test_empty_rows():
    assert calculate_volume([]) == 0
    assert calculate_median_time_to_close([]) == 0
    assert calculate_p90_time_to_close([]) == 0
    assert calculate_open_backlog([]) == 0


def test_p2_working_hours_calculation():
    test_rows = [{
        "raised_at": "2026-01-02T17:00:00",
        "completed_at": "2026-01-05T10:00:00",
        "priority": "P2",
        "p2_allowed_hours": 11,
        "p2_p3_working_hours_only": True,
        "working_days": "MON-SAT"
    }]

    assert calculate_share_closed_within_allowed_time(test_rows) == 100


def test_p1_always_uses_clock_hours():
    test_rows = [{
        "raised_at": "2026-01-02T17:00:00",
        "completed_at": "2026-01-05T10:00:00",
        "priority": "P1",
        "p1_allowed_hours": 11,
        "p2_p3_working_hours_only": True
    }]

    assert calculate_share_closed_within_allowed_time(test_rows) == 0

def test_p3_working_hours_calculation():
    test_rows = [{
        "raised_at": "2026-01-02T17:00:00",
        "completed_at": "2026-01-05T10:00:00",
        "priority": "P3",
        "p3_allowed_hours": 11,
        "p2_p3_working_hours_only": True,
        "working_days": "MON-SAT"
    }]

    assert calculate_share_closed_within_allowed_time(test_rows) == 100


def test_p2_clock_hours_calculation():
    test_rows = [{
        "raised_at": "2026-01-02T17:00:00",
        "completed_at": "2026-01-05T10:00:00",
        "priority": "P2",
        "p2_allowed_hours": 65,
        "p2_p3_working_hours_only": False
    }]

    assert calculate_share_closed_within_allowed_time(test_rows) == 100