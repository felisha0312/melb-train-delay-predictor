import argparse
from pathlib import Path

import pandas as pd
import requests

URL = "https://historical-forecast-api.open-meteo.com/v1/forecast"
MELBOURNE = {"latitude": -37.8136, "longitude": 144.9631}
VARIABLES = ["temperature_2m", "precipitation", "rain", "wind_speed_10m", "wind_gusts_10m"]
OUT_DIR = Path("data/raw/weather")


def fetch_weather(start, end):
    params = {
        **MELBOURNE,
        "start_date": start,
        "end_date": end,
        "hourly": ",".join(VARIABLES),
        "timezone": "Australia/Melbourne",
    }
    r = requests.get(URL, params=params, timeout=30)
    r.raise_for_status()
    df = pd.DataFrame(r.json()["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download hourly Melbourne weather")
    parser.add_argument("start", help="start date, YYYY-MM-DD")
    parser.add_argument("end", help="end date, YYYY-MM-DD")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = fetch_weather(args.start, args.end)
    out = OUT_DIR / f"weather_{args.start}_{args.end}.csv"
    df.to_csv(out, index=False)
    print(f"saved {len(df)} hours to {out}")