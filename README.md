# Melbourne Train Delay Predictor

Predicting Melbourne metro train delays using Victorian public transport open data and weather, with an interactive Streamlit demo.

Work in progress: currently collecting live delay data.

## Data sources
- **GTFS Realtime – Trip Updates (Metro Train)**: live delays, collected every 5-15 minutes via GitHub Actions. Source: [Transport Victoria Open Data](https://opendata.transport.vic.gov.au), CC BY 4.0.
- **GTFS Schedule**: static timetable (routes, stops, trips). Same portal, CC BY 4.0.
- **Weather**: Open-Meteo historical API (planned).

## Setup
1. Clone the repo and create a virtual environment.
2. `pip install -r requirements-dev.txt`
3. Get a free API key from the Transport Victoria Open Data portal and create a `.env` file:
   ```
   PTV_API_KEY=your_key
   TRIP_UPDATES_URL=https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1/metro/trip-updates
   ```
4. Download **GTFS Schedule** from the portal, open folder `2` (Metropolitan Train), and extract `google_transit.zip` into `data/raw/gtfs_static/`.
5. Run `python src/data_collection.py` to collect data locally.

## Project structure
- `src/`: data collection, preprocessing, training
- `notebooks/`: exploration, feature engineering, modeling
- `app/`: Streamlit demo
- `.github/workflows/`: automated data collection

## Results
Coming soon.

## License
MIT. Data © State of Victoria (Department of Transport and Planning), CC BY 4.0.