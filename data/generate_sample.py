#!/usr/bin/env python3
"""Generate a realistic synthetic campus energy dataset for EnergiSense MVP.

Uses only the Python standard library so it runs without pandas/numpy.
Output: data/sample_energy.csv
"""

import csv
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

OUT = Path(__file__).with_name("sample_energy.csv")
START = datetime(2026, 8, 1, 0, 0, 0)
DAYS = 60
BUILDINGS = [
    ("Block-A", "LAB"),
    ("Block-B", "CLASSROOM"),
    ("Hostel-1", "HOSTEL"),
    ("Library", "LIBRARY"),
]
TARIFF = 8.5  # INR per kWh (illustrative)
EMISSION_FACTOR = 0.82  # kg CO2 per kWh (illustrative)


def is_holiday(day: datetime) -> bool:
    # Sundays are holidays; a couple of extra campus holidays
    return day.weekday() == 6 or (day.month == 8 and day.day in (15, 26))


def occupancy_factor(hour: int, btype: str, holiday: bool) -> float:
    if holiday:
        return 0.12 if btype == "HOSTEL" else 0.05
    if btype == "HOSTEL":
        return 0.55 if hour < 7 or hour >= 19 else 0.35
    if 8 <= hour < 18:
        return 0.9 if btype in ("LAB", "CLASSROOM") else 0.75
    return 0.08


def solar_kwh(hour: int, day_of_year: int) -> float:
    if not (6 <= hour <= 18):
        return 0.0
    # Bell curve peaking at noon, seasonal swing
    curve = math.sin((hour - 6) / 12 * math.pi) ** 2
    seasonal = 0.75 + 0.25 * math.sin((day_of_year - 80) / 365 * 2 * math.pi)
    return round(4.8 * curve * seasonal + random.uniform(-0.15, 0.15), 3)


def base_kwh(btype: str) -> float:
    return {"LAB": 26.0, "CLASSROOM": 18.0, "HOSTEL": 14.0, "LIBRARY": 12.0}[btype]


def main() -> None:
    random.seed(26200)
    rows = []
    current = START
    for d in range(DAYS):
        day = START + timedelta(days=d)
        hol = is_holiday(day)
        day_of_year = day.timetuple().tm_yday
        for hour in range(24):
            for idx, (building, btype) in enumerate(BUILDINGS, start=1):
                occ = occupancy_factor(hour, btype, hol)
                noise = random.uniform(0.88, 1.12)
                kwh = round(base_kwh(btype) * occ * noise, 3)
                # Occasional wastage spike: after-hours / holiday high usage
                if (hol and hour in (10, 11, 14) and random.random() < 0.18) or (
                    not hol and hour in (20, 21) and random.random() < 0.08
                ):
                    kwh = round(kwh * random.uniform(2.6, 4.1), 3)
                solar = solar_kwh(hour, day_of_year)
                used_solar = min(solar / len(BUILDINGS), kwh)
                grid = round(max(kwh - used_solar, 0.0), 3)
                rows.append(
                    {
                        "timestamp": (day + timedelta(hours=hour)).strftime("%Y-%m-%d %H:%M:%S"),
                        "building": building,
                        "meter_id": f"M{idx:02d}",
                        "kwh": kwh,
                        "cost": round(kwh * TARIFF, 2),
                        "occupancy": round(occ, 2),
                        "is_holiday": int(hol),
                        "solar_kwh": round(solar / len(BUILDINGS), 3),
                        "grid_kwh": grid,
                        "weather_temp": round(24 + 7 * math.sin((hour - 8) / 24 * 2 * math.pi) + random.uniform(-2, 2), 1),
                    }
                )
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUT}")
    print(f"Date range: {rows[0]['timestamp']} -> {rows[-1]['timestamp']}")
    print(f"Buildings: {', '.join(b for b, _ in BUILDINGS)}")


if __name__ == "__main__":
    main()
