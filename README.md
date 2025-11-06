# NSW Traffic Report

Real-time traffic alerts and transport information for Sydney, NSW using the NSW Transport Live Traffic Hazard Data API.

## Features

- ✅ Real-time traffic incidents and alerts
- � Current roadworks and planned works
- 🎭 Major events affecting traffic
- 🌊 Flood and fire warnings
- 🎨 Rich terminal output with tables and colors
- ⚡ Fast setup with UV package manager
- � Comprehensive traffic data from 17+ endpoints

## Setup

1. **Install UV** (if not already installed):

   ```powershell
   # Windows PowerShell
   iwr https://github.com/astral-sh/uv/releases/latest/download/uv-installer.ps1 | iex
   ```

2. **Install dependencies**:

   ```bash
   uv sync
   ```

3. **Configure API access**:
   - Get your API key from [opendata.transport.nsw.gov.au](https://opendata.transport.nsw.gov.au/)
   - Copy `.env.example` to `.env`: `Copy-Item .env.example .env`
   - Edit `.env` and replace `your_api_key_here` with your actual API key

## Usage

### Complete Traffic Report (Recommended)

```bash
uv run nsw_traffic_report.py
```

### Quick Reports

```bash
# Just current incidents
uv run quick_report.py incidents

# Just current roadworks
uv run quick_report.py roadworks

# Just major events
uv run quick_report.py events

# Show help
uv run quick_report.py help
```

## API Endpoints Used

Based on the official NSW Transport Live Traffic Hazard Data API v2.1:

- **Current Incidents**: `https://api.transport.nsw.gov.au/v1/live/hazards/incident/open`
- **Current Roadworks**: `https://api.transport.nsw.gov.au/v1/live/hazards/roadwork/open`
- **Major Events**: `https://api.transport.nsw.gov.au/v1/live/hazards/majorevent/open`
- **Flood Warnings**: `https://api.transport.nsw.gov.au/v1/live/hazards/flood/open`
- **Fire Warnings**: `https://api.transport.nsw.gov.au/v1/live/hazards/fire/open`
- **Alpine Conditions**: `https://api.transport.nsw.gov.au/v1/live/hazards/alpine/open`

## Data Format

The API returns data in GeoJSON format containing traffic hazards, incidents, and roadworks with geographic coordinates and detailed properties.

## Example Output

```
🚦 NSW Sydney Live Traffic Report
Real-time Traffic Hazards, Incidents & Roadworks

🚨 Current Traffic Incidents (20 showing, 45 total)
┏━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ ID       ┃ Type    ┃ Headline            ┃ Location        ┃ Roads           ┃
┡━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 95130    │ Incident│ Road closure        │ M4 Motorway     │ M4 Motorway     │
│ 212927   │ Roadwork│ Lane closure        │ Harbour Bridge  │ Harbour Bridge  │
└──────────┴─────────┴─────────────────────┴─────────────────┴─────────────────┘

📊 Traffic Data Summary
Current Incidents: 45 active
Current Roadworks: 350 active
Current Events: 23 active
```

## Dependencies

- `requests` - HTTP client for API calls
- `python-dotenv` - Environment variable management
- `rich` - Terminal formatting and display

## Project Files

- **`nsw_traffic_report.py`** - Complete traffic report with all hazard types
- **`quick_report.py`** - Quick runner for specific report types
- **`livetraffichazarddata_2_1.json`** - NSW Transport API Swagger specification
- **`.env.example`** - API key configuration template
- **`pyproject.toml`** - UV project dependencies and configuration
- **`.gitignore`** - Git ignore rules for Python projects

## Real-time Updates

For continuous monitoring, you can run the report periodically:

```bash
# Run every 5 minutes on Windows
while ($true) { uv run nsw_traffic_report.py; Start-Sleep 300 }

# Or use Task Scheduler for automated reports
```
