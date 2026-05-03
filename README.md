![CI/CD](https://github.com/sinan-ozel/business-hours-mcp/actions/workflows/ci.yaml/badge.svg?branch=main)
![Docker Hub](https://img.shields.io/docker/v/sinan-ozel/business-hours-mcp?label=Docker%20Hub)
![License](https://img.shields.io/github/license/sinan-ozel/business-hours-mcp.svg)

# business-hours-mcp

An MCP server that answers questions about business hours. Fully configured via environment variables — no code changes needed.

## Tools

| Tool | Description |
|---|---|
| `get_current_time` | Current time in the business's configured timezone |
| `is_open_now` | Whether the business is open right now, plus time until open/close |
| `get_hours_for_day` | Hours for a given day name (`monday`) or date (`2025-06-01`) |
| `get_upcoming_schedule` | Open/closed status for the next 7 days |

## Quickstart

### Docker

```bash
docker run -p 8000:8000 \
  -e TIMEZONE=America/New_York \
  -e HOURS_MON=09:00-17:00 \
  -e HOURS_TUE=09:00-17:00 \
  -e HOURS_WED=09:00-17:00 \
  -e HOURS_THU=09:00-17:00 \
  -e HOURS_FRI=09:00-17:00 \
  -e HOURS_SAT=closed \
  -e HOURS_SUN=closed \
  sinan-ozel/business-hours-mcp:latest
```

MCP endpoint: `http://localhost:8000/mcp`

### Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "business-hours": {
      "command": "docker",
      "args": [
        "run", "--rm", "-p", "8000:8000",
        "-e", "TIMEZONE=America/New_York",
        "-e", "HOURS_MON=09:00-17:00",
        "-e", "HOURS_TUE=09:00-17:00",
        "-e", "HOURS_WED=09:00-17:00",
        "-e", "HOURS_THU=09:00-17:00",
        "-e", "HOURS_FRI=09:00-17:00",
        "-e", "HOURS_SAT=closed",
        "-e", "HOURS_SUN=closed",
        "sinan-ozel/business-hours-mcp:latest"
      ]
    }
  }
}
```

## Configuration

| Environment Variable | Default | Description |
|---|---|---|
| `TIMEZONE` | `UTC` | Timezone name (IANA format, e.g. `America/New_York`) |
| `HOURS_MON` | `closed` | Monday hours as `HH:MM-HH:MM` or `closed` |
| `HOURS_TUE` | `closed` | Tuesday hours |
| `HOURS_WED` | `closed` | Wednesday hours |
| `HOURS_THU` | `closed` | Thursday hours |
| `HOURS_FRI` | `closed` | Friday hours |
| `HOURS_SAT` | `closed` | Saturday hours |
| `HOURS_SUN` | `closed` | Sunday hours |

## Example Responses

**`get_current_time`**
```json
{
  "timezone": "America/New_York",
  "datetime": "2025-06-02T14:30:00-04:00",
  "date": "2025-06-02",
  "time": "14:30:00",
  "day": "Monday"
}
```

**`is_open_now`** (while open)
```json
{
  "open": true,
  "closes_in": "2 hours and 30 minutes"
}
```

**`is_open_now`** (while closed)
```json
{
  "open": false,
  "opens_in": "18 hours and 15 minutes"
}
```

**`get_hours_for_day`** (`day="monday"`)
```json
{
  "day": "monday",
  "hours": "09:00-17:00"
}
```

**`get_upcoming_schedule`**
```json
{
  "schedule": [
    {"date": "2025-06-02", "day": "Monday", "hours": "09:00-17:00", "status": "open"},
    {"date": "2025-06-03", "day": "Tuesday", "hours": "09:00-17:00", "status": "open"},
    {"date": "2025-06-07", "day": "Saturday", "hours": "closed", "status": "closed"}
  ]
}
```

## Development

Requires Docker only.

```bash
# Run tests
docker compose -f tests/docker-compose.yaml up --build --abort-on-container-exit --exit-code-from test

# Lint
docker compose -f lint/docker-compose.yaml up --build --abort-on-container-exit

# Reformat
docker compose -f reformat/docker-compose.yaml up --build --abort-on-container-exit

# Interactive inspector (browser UI at http://localhost:6274)
docker compose -f inspector/docker-compose.yaml up --build
```
