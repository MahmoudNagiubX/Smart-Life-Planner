from datetime import date, datetime, timezone

from app.services.hasae_engine import generate_daily_smart_plan


def _first_task_start(timezone_name):
    plan = generate_daily_smart_plan(
        tasks=[{"id": "t1", "title": "Study", "priority": "high", "estimated_minutes": 30}],
        prayer_times=[],
        target_date=date(2026, 12, 22),
        wake_time="06:30",
        sleep_time="23:00",
        completed_task_ids=set(),
        timezone_name=timezone_name,
    )
    return min(block["start_time"] for block in plan["blocks"])


def test_plan_starts_at_the_users_local_wake_time():
    # Cairo is two hours ahead of UTC in December.
    assert _first_task_start("Africa/Cairo") == datetime(2026, 12, 22, 4, 30, tzinfo=timezone.utc)


def test_plan_falls_back_to_utc():
    expected = datetime(2026, 12, 22, 6, 30, tzinfo=timezone.utc)
    assert _first_task_start(None) == expected
    assert _first_task_start("Not/AZone") == expected
