# Snow Shovel Weather Agent for Ottawa

A smart agent that analyzes weather conditions in Ottawa, Ontario and provides intelligent recommendations on when to shovel snow based on current conditions and forecasts.

## Features

- Real-time weather data fetching from OpenWeatherMap API
- Snow accumulation tracking and analysis
- 24-hour snow forecast monitoring
- Intelligent shoveling recommendations based on:
  - Current snow accumulation
  - Forecasted snowfall
  - Temperature conditions
  - Time of day
  - Whether snow is still falling
- Severity-based urgency levels (Low, Medium, High)
- Optimal timing suggestions to minimize shoveling effort

## How It Works

The agent analyzes multiple factors to provide smart recommendations:

1. **Current Conditions**: Measures snow accumulation and determines if immediate action is needed
2. **Forecast Analysis**: Looks ahead 24 hours to determine if more snow is coming
3. **Timing Optimization**: Suggests the best time to shovel to avoid multiple sessions
4. **Severity Assessment**: Categorizes snow levels (Light, Moderate, Heavy, Critical)

### Recommendation Levels

- **SHOVEL NOW**: Heavy accumulation requiring immediate action (>5cm)
- **SHOVEL SOON**: Significant snow that should be cleared soon (3-5cm)
- **MONITOR**: Snow is expected, keep checking conditions
- **NO ACTION NEEDED**: Minimal or no snow accumulation

## Setup Instructions

### Prerequisites

- Python 3.7 or higher
- OpenWeatherMap API key (free tier works fine)

### Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd Databricks_Cert
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

3. Get your free OpenWeatherMap API key:
   - Visit: https://openweathermap.org/api
   - Sign up for a free account
   - Generate an API key

4. Configure your environment:
```bash
cp .env.example .env
```

5. Edit `.env` and add your API key:
```
OPENWEATHER_API_KEY=your_actual_api_key_here
LATITUDE=45.4215
LONGITUDE=-75.6972
```

Note: The default coordinates are set for Ottawa, Ontario. You can adjust them if needed.

## Usage

Run the agent:
```bash
python snow_shovel_agent.py
```

The agent will:
1. Fetch current weather conditions for Ottawa
2. Get the 24-hour snow forecast
3. Analyze the data
4. Display a detailed recommendation

### Example Output

```
===========================================================
OTTAWA SNOW SHOVEL RECOMMENDATION
===========================================================
Time: 2025-01-15 08:30:00
Temperature: -5.2°C
Current Conditions: Light snow

ACTION: SHOVEL SOON
-----------------------------------------------------------

CURRENT CONDITIONS:
  Severity: MODERATE
  Snow Amount: 35.0mm
  Moderate snow (35.0mm). Consider shoveling when convenient.

FORECAST:
  Expected Snow (24h): 45.0mm
  Moderate snow expected (45.0mm total). Monitor conditions
  and shovel when accumulation becomes significant.

TIMING ADVICE:
  Snow has paused, but more is expected (45.0mm). Consider
  shoveling now before the next round.
===========================================================
```

## Architecture

The project consists of three main components:

### 1. `weather_service.py`
- Handles all API communication with OpenWeatherMap
- Fetches current weather and forecast data
- Extracts snow-specific information from weather data

### 2. `snow_analyzer.py`
- Contains the intelligence for shoveling recommendations
- Analyzes current conditions and forecasts
- Determines optimal timing for shoveling
- Generates human-readable recommendations

### 3. `snow_shovel_agent.py`
- Main application entry point
- Coordinates weather fetching and analysis
- Formats and displays results

## Configuration

You can customize the following in `.env`:

- `OPENWEATHER_API_KEY`: Your API key
- `LATITUDE`: Location latitude (default: 45.4215 for Ottawa)
- `LONGITUDE`: Location longitude (default: -75.6972 for Ottawa)

## Snow Thresholds

The agent uses the following thresholds (configurable in `snow_analyzer.py`):

- Light Snow: 10mm (1cm)
- Moderate Snow: 30mm (3cm)
- Heavy Snow: 50mm (5cm)
- Critical Snow: 100mm (10cm)

## Automation Ideas

You can automate this agent to run periodically:

### Using Cron (Linux/Mac)
```bash
# Run every 3 hours
0 */3 * * * cd /path/to/Databricks_Cert && python snow_shovel_agent.py
```

### Using Task Scheduler (Windows)
Create a scheduled task to run the script every few hours during winter months.

### Using Python Script
You can modify the agent to send notifications via email, SMS, or push notifications when action is needed.

## API Rate Limits

The free tier of OpenWeatherMap allows:
- 1,000 API calls per day
- 60 calls per minute

Running the agent every 3 hours uses only 8 API calls per day, well within limits.

## Winter Tips

Based on the agent's recommendations:

- **Before Snowfall**: Clear your driveway if the forecast shows heavy snow
- **During Snowfall**: For heavy snow events (>10cm), shovel in stages
- **After Snowfall**: Wait until snow stops unless accumulation is critical
- **Nighttime Snow**: Unless critical, wait until morning for better visibility
- **Temperature**: Shovel before snow compacts into ice (especially above -5°C)

## Troubleshooting

### "Error: Could not fetch current weather data"
- Check your internet connection
- Verify your API key is correct in `.env`
- Ensure your API key is activated (can take a few hours after signup)

### "Error: OPENWEATHER_API_KEY not set"
- Make sure you copied `.env.example` to `.env`
- Verify the API key is set in `.env`

## Future Enhancements

Potential improvements:
- SMS/Email notifications when shoveling is needed
- Integration with smart home systems
- Historical tracking of snow events
- Machine learning to personalize recommendations
- Support for multiple locations
- Integration with municipal snow removal schedules

## License

MIT License

## Contributing

Feel free to submit issues and enhancement requests!