import csv
import gzip
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv
from google.transit import gtfs_realtime_pb2

load_dotenv()
API_KEY = os.environ["PTV_API_KEY"]
URL = os.environ["TRIP_UPDATES_URL"]
OUT_DIR = Path("data/raw/trip_updates")
OUT_DIR.mkdir(parents=True, exist_ok=True)
POLL_SECONDS = 60
FIELDS = ["collected_at", "trip_id", "route_id", "start_date",
          "stop_id", "stop_sequence", "arrival_delay",
          "departure_delay", "arrival_time", "schedule_relationship"]


def fetch():
    r = requests.get(URL, headers={"KeyID": API_KEY}, timeout=30)
    r.raise_for_status()
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(r.content)
    return feed


def event_time(stu):
    if stu.HasField("arrival") and stu.arrival.time:
        return stu.arrival.time
    if stu.HasField("departure") and stu.departure.time:
        return stu.departure.time
    return None


def to_rows(feed, collected_at):
    now_ts = int(datetime.fromisoformat(collected_at).timestamp())
    for ent in feed.entity:
        if not ent.HasField("trip_update"):
            continue
        tu = ent.trip_update
        # first stop the train hasn't passed yet (allow 60s slack)
        nxt = next((s for s in tu.stop_time_update
                    if (event_time(s) or 0) >= now_ts - 60), None)
        if nxt is None:
            continue
        yield {
            "collected_at": collected_at,
            "trip_id": tu.trip.trip_id,
            "route_id": tu.trip.route_id,
            "start_date": tu.trip.start_date,
            "stop_id": nxt.stop_id,
            "stop_sequence": nxt.stop_sequence,
            "arrival_delay": nxt.arrival.delay if nxt.HasField("arrival") else None,
            "departure_delay": nxt.departure.delay if nxt.HasField("departure") else None,
            "arrival_time": event_time(nxt),
            "schedule_relationship": nxt.schedule_relationship,
        }


def save(rows):
    path = OUT_DIR / f"{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.csv.gz"
    new = not path.exists()
    with gzip.open(path, "at", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    while True:
        now = datetime.now(timezone.utc).isoformat()
        try:
            rows = list(to_rows(fetch(), now))
            save(rows)
            print(f"{now}: saved {len(rows)} rows")
        except Exception as e:
            print(f"{now}: error {e}")
        if "--once" in sys.argv:
            break
        time.sleep(POLL_SECONDS)