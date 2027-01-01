#!/usr/bin/env python3
"""Generate a small, intentionally anomalous CSV for manual dashboard testing.

Uses only the Python standard library.
Output: data/test_upload.csv
"""
import csv
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "test_upload.csv"
START = datetime(2026, 12, 14)
DAYS = 7
BUILDINGS = [
    ("Block-A", "LAB", 26.0, "M01"),
    ("Block-B", "CLASSROOM", 18.0, "M02"),
    ("Hostel-1", "HOSTEL", 14.0, "M03"),
    ("Library", "LIBRARY", 12.0, "M04"),
]
TARIFF = 8.5
HOLIDAY = datetime(2026, 12, 16)
# (day offset, hour, building, multiplier) - deliberate wastage spikes
SPIKES = [
    (2, 10, "Block-A", 6.0),
    (2, 11, "Library", 12.0),
    (2, 14, "Block-A", 5.5),
    (2, 14, "Block-B", 10.0),
    (1, 23, "Block-B", 10.0),
    (4, 2, "Hostel-1", 10.0),
    (5, 1, "Block-A", 12.0),
    (3, 22, "Library", 9.0),
]


def main() -> None:
    random.seed(9091)
    rows = []
    for d in range(DAYS):
        day = START + timedelta(days=d)
        hol = day == HOLIDAY
        doy = day.timetuple().tm_yday
        for hour in range(24):
            for building, btype, base, meter in BUILDINGS:
                if btype == "HOSTEL":
                    occ = 0.62 if hour < 7 or hour >= 19 else 0.32
                elif 8 <= hour < 18:
                    occ = 0.92 if btype in ("LAB", "CLASSROOM") else 0.78
                else:
                    occ = 0.07

                kwh = round(base * occ * random.uniform(0.90, 1.10), 3)
                for sd, sh, sb, mult in SPIKES:
                    if d == sd and hour == sh and building == sb:
                        kwh = round(kwh * mult, 3)

                # Solar bell curve 07:00-17:00 split evenly across buildings
                solar = 0.0
                if 7 <= hour <= 17:
                    curve = math.sin((hour - 7) / 10 * math.pi) ** 2
                    seasonal = 0.85 + 0.15 * math.sin((doy - 80) / 365 * 2 * math.pi)
                    solar = round(5.6 * curve * seasonal / len(BUILDINGS) + random.uniform(-0.05, 0.05), 3)
                    solar = max(0.0, solar)
                grid = round(max(kwh - solar, 0.0), 3)
                rows.append({
                    "timestamp": (day + timedelta(hours=hour)).strftime("%Y-%m-%d %H:%M:%S"),
                    "building": building,
                    "meter_id": meter,
                    "kwh": kwh,
                    "cost": round(kwh * TARIFF, 2),
                    "occupancy": round(occ, 2),
                    "is_holiday": int(hol),
                    "solar_kwh": solar,
                    "grid_kwh": grid,
                    "weather_temp": round(23 + 6 * math.sin((hour - 8) / 24 * 2 * math.pi) + random.uniform(-1.5, 1.5), 1),
                })

    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUT}")
    print(f"Range: {rows[0]['timestamp']} -> {rows[-1]['timestamp']}")
    print(f"Total kWh: {sum(r['kwh'] for r in rows):.2f}")


if __name__ == "__main__":
    main()
