import pytest

pytestmark = pytest.mark.anyio


class TestGetCurrentTime:
    async def test_returns_timezone(self, mcp_tools):
        result = await mcp_tools("get_current_time")
        assert result["timezone"] == "America/New_York"

    async def test_returns_date(self, mcp_tools):
        result = await mcp_tools("get_current_time")
        assert "date" in result

    async def test_returns_time(self, mcp_tools):
        result = await mcp_tools("get_current_time")
        assert "time" in result

    async def test_returns_day(self, mcp_tools):
        result = await mcp_tools("get_current_time")
        assert "day" in result

    async def test_returns_datetime(self, mcp_tools):
        result = await mcp_tools("get_current_time")
        assert "datetime" in result


class TestIsOpenNow:
    async def test_returns_open_field(self, mcp_tools):
        result = await mcp_tools("is_open_now")
        assert "open" in result

    async def test_open_is_bool(self, mcp_tools):
        result = await mcp_tools("is_open_now")
        assert isinstance(result["open"], bool)

    async def test_closed_has_opens_in(self, mcp_tools):
        result = await mcp_tools("is_open_now")
        if not result["open"]:
            assert "opens_in" in result

    async def test_open_has_closes_in(self, mcp_tools):
        result = await mcp_tools("is_open_now")
        if result["open"]:
            assert "closes_in" in result


class TestGetHoursForDay:
    async def test_monday_hours(self, mcp_tools):
        result = await mcp_tools("get_hours_for_day", day="monday")
        assert result["hours"] == "09:00-17:00"

    async def test_saturday_closed(self, mcp_tools):
        result = await mcp_tools("get_hours_for_day", day="saturday")
        assert result["hours"] == "closed"

    async def test_sunday_closed(self, mcp_tools):
        result = await mcp_tools("get_hours_for_day", day="sunday")
        assert result["hours"] == "closed"

    async def test_date_format(self, mcp_tools):
        result = await mcp_tools("get_hours_for_day", day="2025-01-06")
        assert result["hours"] == "09:00-17:00"

    async def test_invalid_day_returns_error(self, mcp_tools):
        result = await mcp_tools("get_hours_for_day", day="notaday")
        assert "error" in result

    async def test_short_name(self, mcp_tools):
        result = await mcp_tools("get_hours_for_day", day="mon")
        assert result["hours"] == "09:00-17:00"


class TestGetUpcomingSchedule:
    async def test_returns_schedule(self, mcp_tools):
        result = await mcp_tools("get_upcoming_schedule")
        assert "schedule" in result

    async def test_schedule_has_7_days(self, mcp_tools):
        result = await mcp_tools("get_upcoming_schedule")
        assert len(result["schedule"]) == 7

    async def test_schedule_entry_has_fields(self, mcp_tools):
        result = await mcp_tools("get_upcoming_schedule")
        entry = result["schedule"][0]
        assert "date" in entry
        assert "day" in entry
        assert "hours" in entry
        assert "status" in entry

    async def test_schedule_status_values(self, mcp_tools):
        result = await mcp_tools("get_upcoming_schedule")
        for entry in result["schedule"]:
            assert entry["status"] in ("open", "closed")
