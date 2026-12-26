"""Calendar integration tool: generates RFC 5545 .ics schedules for 7-day plans."""

from datetime import date, datetime, timedelta
from typing import Iterable

from app.config import get_settings
from app.db import models


def calendar_integration_status() -> dict[str, bool | str]:
    settings = get_settings()
    configured = bool(
        settings.google_calendar_client_id.strip()
        and settings.google_calendar_client_secret.strip()
        and "your-" not in settings.google_calendar_client_id.lower()
    )
    return {
        "google_calendar_configured": configured,
        "ics_export_available": True,
        "mode": "oauth" if configured else "ics_download",
    }


def _ics_escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def export_plan_ics(plan: models.Plan, tasks: Iterable[models.Task]) -> str:
    """Build an .ics calendar feed for the 7-day plan starting at plan.week_start."""
    start_date = plan.week_start or date.today()
    stamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//PlaceMentor//7-Day Placement Plan//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]

    day_offsets: dict[int, int] = {}
    for task in tasks:
        day_num = max(1, min(7, int(task.day or 1)))
        slot = day_offsets.get(day_num, 0)
        day_offsets[day_num] = slot + 1

        event_day = start_date + timedelta(days=day_num - 1)
        start_hour = 18 + (slot * 1)  # 6 PM, 7 PM, ...
        dt_start = datetime(event_day.year, event_day.month, event_day.day, min(22, start_hour), 0, 0)
        dt_end = dt_start + timedelta(minutes=max(15, int(task.est_minutes or 30)))

        lines.extend(
            [
                "BEGIN:VEVENT",
                f"UID:placementor-plan-{plan.id}-task-{task.id}@placementor.local",
                f"DTSTAMP:{stamp}",
                f"DTSTART:{dt_start.strftime('%Y%m%dT%H%M%S')}",
                f"DTEND:{dt_end.strftime('%Y%m%dT%H%M%S')}",
                f"SUMMARY:{_ics_escape(f'[PlaceMentor Day {day_num}] {task.title}')}",
                f"DESCRIPTION:{_ics_escape(f'{task.task_type} · {task.description}')}",
                "END:VEVENT",
            ]
        )

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"

