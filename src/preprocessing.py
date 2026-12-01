from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def load_trip_updates(raw=RAW):
    """Read every collected trip-update file into one table."""
    files = sorted((raw / "trip_updates").glob("*.csv*"))
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df["collected_at"] = pd.to_datetime(df["collected_at"], format="ISO8601")
    df["stop_id"] = df["stop_id"].astype(str)
    return df


def load_static(raw=RAW):
    """Read the timetable lookups for line and station names."""
    routes = pd.read_csv(raw / "gtfs_static" / "routes.txt")
    stops = pd.read_csv(raw / "gtfs_static" / "stops.txt", dtype={"stop_id": str})
    return routes, stops


def clean(trips_rt, routes, stops):
    """Add names, Melbourne time and delay in minutes, then keep the
    last observation per train per station."""
    df = trips_rt.merge(routes[["route_id", "route_short_name"]], on="route_id", how="left")
    df = df.merge(stops[["stop_id", "stop_name"]], on="stop_id", how="left")
    df = df.rename(columns={"route_short_name": "line", "stop_name": "station"})

    df["delay_min"] = df["arrival_delay"].fillna(df["departure_delay"]) / 60
    arrival = pd.to_datetime(df["arrival_time"], unit="s", utc=True)
    df["arrival_dt"] = (arrival.fillna(df["collected_at"])
                        .dt.tz_convert("Australia/Melbourne"))
    df["hour"] = df["arrival_dt"].dt.hour
    df["weekday"] = df["arrival_dt"].dt.day_name()

    df = (df.sort_values("collected_at")
            .drop_duplicates(subset=["trip_id", "start_date", "stop_id"], keep="last"))
    return df.reset_index(drop=True)


def load_clean(raw=RAW):
    """One call to get the cleaned delay table."""
    trips_rt = load_trip_updates(raw)
    routes, stops = load_static(raw)
    return clean(trips_rt, routes, stops)


if __name__ == "__main__":
    df = load_clean()
    print(df.shape)
    print(df[["line", "station", "delay_min", "hour", "weekday"]].head())