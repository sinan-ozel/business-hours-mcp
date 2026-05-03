import logging
import os
from datetime import datetime, time, timedelta
from typing import Annotated
from zoneinfo import ZoneInfo

from fastmcp import FastMCP
from pydantic import Field

mcp = FastMCP("business-hours-mcp")


class _SuppressMCPUnionValidation(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return not record.getMessage().startswith("Failed to validate request:")


logging.getLogger().addFilter(_SuppressMCPUnionValidation())


def _get_timezone() -> ZoneInfo:
    return ZoneInfo(os.environ.get("TIMEZONE", "UTC"))


def _parse_hours(hours_str: str) -> tuple:
    if hours_str.strip().lower() == "closed":
        return None, None
    start_str, end_str = hours_str.split("-")
    return time.fromisoformat(start_str.strip()), time.fromisoformat(
        end_str.strip()
    )


def _get_weekly_hours() -> dict:
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    return {
        d.lower(): _parse_hours(os.environ.get(f"HOURS_{d}", "closed"))
        for d in days
    }


def _get_day_name(date) -> str:
    return ["mon", "tue", "wed", "thu", "fri", "sat", "sun"][date.weekday()]


def _format_timedelta(td: timedelta) -> str:
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    if hours > 0 and minutes > 0:
        return (
            f"{hours} hour{'s' if hours != 1 else ''} and "
            f"{minutes} minute{'s' if minutes != 1 else ''}"
        )
    elif hours > 0:
        return f"{hours} hour{'s' if hours != 1 else ''}"
    elif minutes > 0:
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    return "less than a minute"


def _is_open_now(tz, weekly_hours):
    now = datetime.now(tz)
    start_time, end_time = weekly_hours.get(_get_day_name(now), (None, None))
    if start_time is not None and end_time is not None:
        now_time = now.time()
        if start_time <= now_time < end_time:
            close_dt = now.replace(
                hour=end_time.hour,
                minute=end_time.minute,
                second=0,
                microsecond=0,
            )
            return True, "closes_in", _format_timedelta(close_dt - now)
        if now_time < start_time:
            open_dt = now.replace(
                hour=start_time.hour,
                minute=start_time.minute,
                second=0,
                microsecond=0,
            )
            return False, "opens_in", _format_timedelta(open_dt - now)
    for days_ahead in range(1, 8):
        future_date = now.date() + timedelta(days=days_ahead)
        future_start, _ = weekly_hours.get(
            _get_day_name(future_date), (None, None)
        )
        if future_start is not None:
            future_open_dt = datetime(
                future_date.year,
                future_date.month,
                future_date.day,
                future_start.hour,
                future_start.minute,
                tzinfo=tz,
            )
            return False, "opens_in", _format_timedelta(future_open_dt - now)
    return False, None, None


@mcp.tool(annotations={"title": "Get Current Time", "readOnlyHint": True})
def get_current_time() -> dict:
    """Get the current time in the business's local timezone."""
    tz = _get_timezone()
    now = datetime.now(tz)
    return {
        "timezone": os.environ.get("TIMEZONE", "UTC"),
        "datetime": now.isoformat(),
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "day": now.strftime("%A"),
    }


@mcp.tool(annotations={"title": "Is Open Now", "readOnlyHint": True})
def is_open_now() -> dict:
    """Check if the business is currently open or closed."""
    tz = _get_timezone()
    weekly_hours = _get_weekly_hours()
    is_open, key, value = _is_open_now(tz, weekly_hours)
    result = {"open": is_open}
    if value:
        result[key] = value
    return result


@mcp.tool(annotations={"title": "Get Hours for Day", "readOnlyHint": True})
def get_hours_for_day(
    day: Annotated[
        str,
        Field(
            json_schema_extra={
                "type": "string",
                "not": {"type": "null"},
                "description": "Day name (mon, tue, etc.) or date (YYYY-MM-DD).",
            }
        ),
    ],
) -> dict:
    """Get business hours for a specific day."""
    weekly_hours = _get_weekly_hours()
    day_input = day.strip().lower()
    day_map = {
        "mon": "mon",
        "monday": "mon",
        "tue": "tue",
        "tues": "tue",
        "tuesday": "tue",
        "wed": "wed",
        "wednesday": "wed",
        "thu": "thu",
        "thurs": "thu",
        "thursday": "thu",
        "fri": "fri",
        "friday": "fri",
        "sat": "sat",
        "saturday": "sat",
        "sun": "sun",
        "sunday": "sun",
    }
    if day_input in day_map:
        start, end = weekly_hours.get(day_map[day_input], (None, None))
    else:
        try:
            date = datetime.strptime(day_input, "%Y-%m-%d").date()
            start, end = weekly_hours.get(_get_day_name(date), (None, None))
        except ValueError:
            return {
                "error": f"Invalid day format: {day}. Use day name or YYYY-MM-DD."
            }
    if start is None or end is None:
        return {"day": day, "hours": "closed"}
    return {
        "day": day,
        "hours": f"{start.strftime('%H:%M')}-{end.strftime('%H:%M')}",
    }


@mcp.tool(annotations={"title": "Get Upcoming Schedule", "readOnlyHint": True})
def get_upcoming_schedule() -> dict:
    """Get the business schedule for the next 7 days."""
    tz = _get_timezone()
    weekly_hours = _get_weekly_hours()
    now = datetime.now(tz)
    schedule = []
    for i in range(7):
        date = now.date() + timedelta(days=i)
        start, end = weekly_hours.get(_get_day_name(date), (None, None))
        hours = (
            "closed"
            if start is None
            else f"{start.strftime('%H:%M')}-{end.strftime('%H:%M')}"
        )
        schedule.append(
            {
                "date": date.strftime("%Y-%m-%d"),
                "day": date.strftime("%A"),
                "hours": hours,
                "status": "closed" if start is None else "open",
            }
        )
    return {"schedule": schedule}


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)
