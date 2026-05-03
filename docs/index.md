# business-hours-mcp

An MCP server that answers questions about business hours. Configure it entirely via environment variables — no code changes needed.

## Tools

### `get_current_time`

Returns the current time in the business's configured timezone.

```json
{
  "timezone": "America/New_York",
  "datetime": "2025-06-02T14:30:00-04:00",
  "date": "2025-06-02",
  "time": "14:30:00",
  "day": "Monday"
}
```

### `is_open_now`

Returns whether the business is currently open, plus time until next open or close.

```json
{ "open": true, "closes_in": "2 hours and 30 minutes" }
```

```json
{ "open": false, "opens_in": "18 hours and 15 minutes" }
```

### `get_hours_for_day`

Returns hours for a day name (`monday`, `tue`) or ISO date (`2025-06-02`).

```json
{ "day": "monday", "hours": "09:00-17:00" }
```

```json
{ "day": "saturday", "hours": "closed" }
```

### `get_upcoming_schedule`

Returns open/closed status for the next 7 days.

```json
{
  "schedule": [
    { "date": "2025-06-02", "day": "Monday", "hours": "09:00-17:00", "status": "open" },
    { "date": "2025-06-07", "day": "Saturday", "hours": "closed", "status": "closed" }
  ]
}
```

## Configuration

Set these environment variables when running the container:

| Variable | Default | Description |
|---|---|---|
| `TIMEZONE` | `UTC` | IANA timezone name (e.g. `America/New_York`, `Europe/London`) |
| `HOURS_MON` | `closed` | Hours as `HH:MM-HH:MM` or `closed` |
| `HOURS_TUE` | `closed` | |
| `HOURS_WED` | `closed` | |
| `HOURS_THU` | `closed` | |
| `HOURS_FRI` | `closed` | |
| `HOURS_SAT` | `closed` | |
| `HOURS_SUN` | `closed` | |

## Running

```bash
docker run -p 8000:8000 \
  -e TIMEZONE=America/New_York \
  -e HOURS_MON=09:00-17:00 \
  -e HOURS_TUE=09:00-17:00 \
  -e HOURS_WED=09:00-17:00 \
  -e HOURS_THU=09:00-17:00 \
  -e HOURS_FRI=09:00-17:00 \
  sinan-ozel/business-hours-mcp:latest
```

MCP endpoint: `http://localhost:8000/mcp`
