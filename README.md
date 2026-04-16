## Weather Data Analyzer & Forecast Dashboard (Flask)

Layered, loosely-coupled Flask app:

- **Routes**: Flask controllers (HTML + JSON APIs)
- **Services**: business logic (OpenWeather fetch + prediction)
- **Repository**: data access (SQLAlchemy implementation; interface-driven)
- **Models**: ORM models + domain DTOs

### Setup

1. Create a virtualenv and install deps:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

2. Configure environment:

- Copy `.env.example` → `.env`
- Set **`OPENWEATHER_API_KEY`** (from OpenWeatherMap)

3. Run:

```bash
python run.py
```

Open `http://127.0.0.1:5000`.

### Pages

- **Home**: live current weather (AJAX) + stores a historical record each fetch
- **Trends**: Chart.js temperature + humidity history (AJAX)
- **Prediction**: linear regression next \(N\) days (AJAX)

### Swap components (loose coupling)

Concrete implementations are wired in `app/container.py` and used via interfaces:

- `WeatherService` (swap API provider)
- `DataRepository` (swap SQLite/MySQL/repo)
- `PredictionService` (swap model/logic)

