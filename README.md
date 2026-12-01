# 🚆 Melbourne Train Delay Predictor

Predicting delays on Melbourne's metropolitan trains from live
Transport Victoria data, combined with weather data.

**Status:** collecting data (officially started 1 Dec 2026). Exploration, cleaning and a basic dashboard are working. The model comes next.

## Why
Delays affect thousands of commuters every day. This project asks which lines, times and weather conditions make a delay more likely and whether they can be predicted ahead of time.

## Data
- **GTFS Realtime trip updates** (Transport Victoria Open Data API):
  live delay at every stop, collected every 10 minutes.
- **GTFS static timetable:** line and station names.
- **Open-Meteo:** hourly Melbourne rain, temperature and wind.

## How it works
1. **Collection:** a GitHub Actions workflow (`collect.yml`) saves a snapshot every 10 minutes. It's started by cron-job org, because GitHub's own schedule is unreliable on the free plan.
2. **Weather:** `src/weather.py` downloads hourly weather for any date range.
3. **Cleaning:** `src/preprocessing.py` adds line and station names, converts to Melbourne time, computes delay in minutes and removes duplicate observations.
4. **Exploration:** `notebooks/` holds the analysis and charts.
5. **App:** `app/app.py` is a Streamlit dashboard of delays by line and hour.

## Project structure
    .github/workflows/   scheduled data collection
    app/                 Streamlit dashboard
    data/raw/            collected data (not committed)
    notebooks/           exploration
    src/                 reusable scripts

## Run it yourself
    pip install -r requirements.txt
    python src/weather.py 2026-11-30 2026-12-01
    streamlit run app/app.py

You'll need your own Transport Victoria API key to collect data.

## Roadmap
- [x] Automated data collection
- [x] Weather download and cleaning pipeline
- [x] Dashboard skeleton
- [ ] Delay by hour and weekday analysis
- [ ] Delay prediction model
- [ ] Deploy the app