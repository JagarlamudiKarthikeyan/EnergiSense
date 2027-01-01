# API Response Examples

Example JSON responses from the EnergiSense API, using the default sample dataset (`data/sample_energy.csv`).

## GET /

```json
{
  "service": "EnergiSense API",
  "status": "ok"
}
```

## POST /api/upload

Request: multipart form-data, field name `file`

```json
{
  "message": "Upload successful. Dataset replaced.",
  "rows": 5760,
  "buildings": ["Block-A", "Block-B", "Hostel-1", "Library"]
}
```

## GET /api/summary

```json
{
  "total_kwh": 35874.011,
  "estimated_cost": 304929.094,
  "peak_hour": 11,
  "buildings": [
    {
      "building": "Block-A",
      "total_kwh": 9124.321,
      "estimated_cost": 77556.729,
      "peak_hour": 11
    },
    {
      "building": "Block-B",
      "total_kwh": 6342.189,
      "estimated_cost": 53908.607,
      "peak_hour": 11
    },
    {
      "building": "Hostel-1",
      "total_kwh": 11873.456,
      "estimated_cost": 100924.376,
      "peak_hour": 19
    },
    {
      "building": "Library",
      "total_kwh": 8534.045,
      "estimated_cost": 72539.383,
      "peak_hour": 10
    }
  ]
}
```

## GET /api/prediction

```json
{
  "target_date": "2026-09-30",
  "predicted_kwh": 710.570,
  "by_building": [
    {
      "building": "Block-A",
      "predicted_kwh": 263.942
    },
    {
      "building": "Block-B",
      "predicted_kwh": 183.888
    },
    {
      "building": "Hostel-1",
      "predicted_kwh": 159.472
    },
    {
      "building": "Library",
      "predicted_kwh": 103.268
    }
  ],
  "note": "estimated"
}
```

## GET /api/forecast

```json
{
  "start_date": "2026-09-30",
  "days": [
    { "date": "2026-09-30", "predicted_kwh": 710.570 },
    { "date": "2026-10-01", "predicted_kwh": 708.324 },
    { "date": "2026-10-02", "predicted_kwh": 708.853 },
    { "date": "2026-10-03", "predicted_kwh": 710.539 },
    { "date": "2026-10-04", "predicted_kwh": 710.049 },
    { "date": "2026-10-05", "predicted_kwh": 717.595 },
    { "date": "2026-10-06", "predicted_kwh": 705.666 }
  ],
  "total_kwh": 4971.597,
  "note": "estimated"
}
```

## GET /api/anomalies

```json
{
  "anomalies": [
    {
      "building": "Block-A",
      "timestamp": "2026-08-15 22:00:00",
      "kwh": 45.210,
      "score": -0.412345,
      "reason": "after-hours spike",
      "status": "possible"
    },
    {
      "building": "Hostel-1",
      "timestamp": "2026-08-16 10:00:00",
      "kwh": 38.760,
      "score": -0.389123,
      "reason": "high usage on holiday",
      "status": "possible"
    }
  ]
}
```

## GET /api/recommendations

```json
{
  "recommendations": [
    {
      "building": "Block-A",
      "time_slot": "11:00-14:00",
      "action": "Shift flexible loads to the solar window (11:00-14:00)",
      "rationale": "Solar generation appears available around 11:00-14:00 (avg about 2.45 kWh observed in sample). Shifting flexible loads (e.g., water pumping or other deferrable tasks) into this window may increase on-site solar use and reduce grid draw. Estimated saving is approximate (~0.15 kg CO2e at 0.82 kg/kWh).",
      "estimated_saving_kwh": 0.182
    },
    {
      "building": "Block-A",
      "time_slot": "22:00-23:00",
      "action": "Stagger non-essential loads away from the 22:00-22:00 peak",
      "rationale": "Observed peak usage for Block-A is around 22:00-22:00 (avg about 12.34 kWh in sample). Staggering non-essential loads to an adjacent off-peak slot (for example 23:00-00:00) may reduce peak demand. Estimated saving is approximate and assumes about 10% of peak load can be shifted.",
      "estimated_saving_kwh": 1.234
    }
  ]
}
```

## GET /api/sustainability

```json
{
  "total_kwh": 35874.011,
  "estimated_cost": 304929.094,
  "solar_kwh": 1434.084,
  "grid_kwh": 34439.927,
  "renewable_share_pct": 4.0,
  "estimated_emissions_kg": 28240.740,
  "estimated_emissions_avoided_kg": 1175.949,
  "note": "estimated"
}
```

## Notes
- All numbers are plain JSON `float`/`int` (no numpy types).
- Empty results still return exact contract keys.
- Wastage flags are **possible** until verified.
- Emissions/savings are **estimated** (0.82 kg CO2/kWh factor).
