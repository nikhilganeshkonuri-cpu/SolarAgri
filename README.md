# SOLAR FARM AI

**SOLAR FARM AI** is an agrivoltaic telemetry, predictive maintenance, 24-hour solar forecasting, and digital-twin simulation platform for **Helios Agro-Solar Park** (1,250 kW PV capacity + 800 kWh battery storage across 6 dual-use solar-crop zones).

---

## Project Structure

```text
Agriculture/
├── backend/
│   ├── ai_engine.py         # Forecasting, Z-score anomaly detection, digital twin, copilot
│   ├── config_loader.py     # Cached loader for config/settings.json
│   ├── db.py                # SQLite WAL initialization & 48h baseline data seeder
│   ├── routes.py            # REST API router (/api/*)
│   ├── server.py            # FastThreadingHTTPServer with gzip & static asset cache
│   └── test_solar_farm.py   # Unit & integration test suite
├── config/
│   └── settings.json        # Server, DB paths, farm tariffs/capacity, AI thresholds
├── database/
│   ├── schema.sql           # Relational SQLite schema
│   └── solar_farm.db        # Auto-initialized SQLite database
├── frontend/
│   ├── index.html           # Multi-view SPA shell & modals
│   ├── styles.css           # Dark-slate, solar-amber, and emerald telemetry theme
│   └── app.js               # Bootstrap loader, SVG charts, copilot & simulator UI
└── README.md
```

---

## Key Features

- **Command Center**: Real-time PV output, 24-hour energy yield, park efficiency, battery SOC, open AI alerts, CO₂ offset, historical vs. AI forecast SVG chart, and per-zone panel wash / tilt controls.
- **AI Forecast & Tilt Optimization**: 24-hour generation forecast using a NumPy OLS residual performance-ratio + clear-sky irradiance model (`generate_24h_forecast`), plus recommended tracker tilt angles and solar-surplus irrigation window scores (`optimize_agrivoltaic_dispatch`).
- **Predictive Diagnostics**: Statistical Z-score peer efficiency scanning (`run_anomaly_scan`) for thermal derating, string hotspots, dust soiling drift, and crop moisture deficits with one-click alert resolution.
- **Agrivoltaic Crops**: Tracks paired crops (`Cherry Tomatoes`, `Baby Spinach`, `Alfalfa Forage`, `Sweet Peppers`, `Strawberries`, `Wildflower & Clover`), soil moisture targets, canopy PAR light balance, and solar-surplus drip irrigation triggers.
- **Digital Twin Simulator**: Interactive 24-hour what-if engine (`run_digital_twin_simulation`) testing cloud cover, peak ambient temperature, array tilt angle, panel cleanliness, and irrigation dispatch modes.
- **AI Farm Copilot**: Floating assistant (`answer_copilot_query`) answering operator questions on cleaning priorities, open faults, 24-hour forecasts, and crop irrigation using live SQLite telemetry.

---

## Prerequisites

- **Python 3.14** (or Python 3.10+)
- Python packages: `numpy`, `pandas` (standard library `sqlite3` and `http.server` are used for database and HTTP serving — no Node.js or external web framework required).

---

## Running the Application

From the `Agriculture/` root directory:

```powershell
# Start the backend + static frontend server (initializes database/solar_farm.db automatically)
& "C:\Users\Maheswari\AppData\Local\Programs\Python\Python314\python.exe" backend/server.py
```

Once running, open the web app in your browser:

- **Web UI**: http://127.0.0.1:8080
- **Health Check**: http://127.0.0.1:8080/api/health

---

## Running Tests

```powershell
& "C:\Users\Maheswari\AppData\Local\Programs\Python\Python314\python.exe" backend/test_solar_farm.py
```

---

## Configuration (`config/settings.json`)

- `server`: Host (`127.0.0.1`), port (`8080`), and CORS origin (`*`).
- `database`: Relative paths to `database/solar_farm.db` and `database/schema.sql`.
- `farm`: Park name (`Helios Agro-Solar Park`), coordinates (`36.7378 N, 119.7871 W`), total capacity (`1250.0` kW), battery capacity (`800.0` kWh), grid/feed-in tariffs, and CO₂ factor (`0.42` kg/kWh).
- `ai_thresholds`: Warning/critical efficiency thresholds, module temperature warning, soiling loss warning, and minimum soil moisture threshold.

---

## Database Schema (`database/schema.sql`)

- `solar_zones`: Array metadata, capacity, tilt/azimuth, tracker type, inverter ID, paired crop, status, and soiling index.
- `telemetry_logs`: Hourly irradiance, ambient/module temperature, actual vs. expected kW, efficiency, inverter voltage, soil moisture, and crop PAR.
- `maintenance_alerts`: AI-detected alerts with diagnosis, recommended action, estimated daily kWh loss, confidence, and open/resolved status.
- `agrivoltaic_crops`: Crop blocks, growth stage, moisture targets, PAR balance, irrigation status, and yield health score.
- `energy_dispatch`: Hourly generation, farm load, irrigation load, battery SOC/flow, and grid export.
- `ai_forecasts`: Cached 24-hour generation predictions, confidence bounds, recommended tilt, and irrigation scores.

---

## REST API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Server health and active zone count |
| `GET` | `/api/bootstrap` | Single-request payload for dashboard, forecast, optimization, alerts, crops, and simulation |
| `GET` | `/api/dashboard` | KPIs, latest zone telemetry, 24h dispatch, and forecast series |
| `GET` | `/api/zones` | List all solar-agrivoltaic zones with latest telemetry |
| `POST` | `/api/zones` | Create a new solar-agrivoltaic zone with seeded 24h telemetry |
| `PATCH` | `/api/zones/{id}` | Update zone tilt, soiling index, status, or run panel wash (`clean_panels`) |
| `GET` | `/api/telemetry` | Hourly park or per-zone (`?zone_id=&hours=`) telemetry logs |
| `GET` | `/api/forecasts` | Cached 24h AI solar forecast |
| `POST` | `/api/forecasts/refresh` | Recalculate 24h AI forecast from recent telemetry |
| `GET` | `/api/alerts` | List maintenance alerts (`?status=all\|open\|resolved`) |
| `POST` | `/api/alerts/scan` | Run Z-score & thermal anomaly scan across all zones |
| `POST` | `/api/alerts/{id}/resolve` | Resolve alert and apply remediation state updates |
| `GET` | `/api/crops` | List agrivoltaic crop blocks |
| `POST` | `/api/crops/{id}/irrigate` | Execute solar-surplus drip irrigation cycle |
| `GET` | `/api/optimize` | Per-zone AI tracker tilt and irrigation recommendations |
| `POST` | `/api/simulate` | Run 24h Digital Twin simulation with custom weather/tilt/irrigation parameters |
| `POST` | `/api/ai/ask` | Query the AI Farm Copilot (`{"question": "..."}`) |
