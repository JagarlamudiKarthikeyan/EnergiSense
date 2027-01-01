/*
 * EnergiSense frontend — no-build React 18 app.
 * Loaded as text/babel by Babel Standalone from index.html.
 */
const API_BASE =
  window.ENERGISENSE_API_BASE ||
  (location.hostname === "localhost" || location.hostname === "127.0.0.1"
    ? location.port === "3000"
      ? "http://localhost:8000/api"
      : `${location.origin}/api`
    : `${location.origin}/api`);
const { useState, useEffect, useRef } = React;

/* Empty structures always mirror the keys in CONTRACT.md. */
const EMPTY_SUMMARY = { total_kwh: 0, estimated_cost: 0, peak_hour: 0, buildings: [] };
const EMPTY_PREDICTION = { target_date: "", predicted_kwh: 0, by_building: [], note: "estimated" };
const EMPTY_ANOMALIES = { anomalies: [] };
const EMPTY_RECOMMENDATIONS = { recommendations: [] };
const EMPTY_SUSTAINABILITY = {
  total_kwh: 0,
  estimated_cost: 0,
  solar_kwh: 0,
  grid_kwh: 0,
  renewable_share_pct: 0,
  estimated_emissions_kg: 0,
  estimated_emissions_avoided_kg: 0,
  note: "estimated",
};
const EMPTY_FORECAST = { start_date: "", days: [], total_kwh: 0, note: "estimated" };

const ENDPOINTS = [
  "/summary",
  "/prediction",
  "/anomalies",
  "/recommendations",
  "/sustainability",
  "/forecast",
];
const FALLBACKS = [
  EMPTY_SUMMARY,
  EMPTY_PREDICTION,
  EMPTY_ANOMALIES,
  EMPTY_RECOMMENDATIONS,
  EMPTY_SUSTAINABILITY,
  EMPTY_FORECAST,
];

const asArray = (value) => (Array.isArray(value) ? value : []);
const asNumber = (value, fallback = 0) => {
  if (typeof value === "number" && Number.isFinite(value)) return value;
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : fallback;
};
const asString = (value, fallback = "") => {
  if (typeof value === "string") return value;
  return value == null ? fallback : String(value);
};
const asObject = (value) => (value && typeof value === "object" && !Array.isArray(value) ? value : {});

function normalizeSummary(data) {
  const raw = asObject(data);
  return {
    total_kwh: asNumber(raw.total_kwh),
    estimated_cost: asNumber(raw.estimated_cost),
    peak_hour: asNumber(raw.peak_hour),
    buildings: asArray(raw.buildings).map((entry) => {
      const item = asObject(entry);
      return {
        building: asString(item.building),
        total_kwh: asNumber(item.total_kwh),
        estimated_cost: asNumber(item.estimated_cost),
        peak_hour: asNumber(item.peak_hour),
      };
    }),
  };
}

function normalizePrediction(data) {
  const raw = asObject(data);
  return {
    target_date: asString(raw.target_date),
    predicted_kwh: asNumber(raw.predicted_kwh),
    by_building: asArray(raw.by_building).map((entry) => {
      const item = asObject(entry);
      return {
        building: asString(item.building),
        predicted_kwh: asNumber(item.predicted_kwh),
      };
    }),
    note: asString(raw.note, "estimated"),
  };
}

function normalizeAnomalies(data) {
  const raw = asObject(data);
  return {
    anomalies: asArray(raw.anomalies).map((entry) => {
      const item = asObject(entry);
      return {
        building: asString(item.building),
        timestamp: asString(item.timestamp),
        kwh: asNumber(item.kwh),
        score: asNumber(item.score),
        reason: asString(item.reason),
        status: asString(item.status, "possible"),
      };
    }),
  };
}

function normalizeRecommendations(data) {
  const raw = asObject(data);
  return {
    recommendations: asArray(raw.recommendations).map((entry) => {
      const item = asObject(entry);
      return {
        building: asString(item.building),
        time_slot: asString(item.time_slot),
        action: asString(item.action),
        rationale: asString(item.rationale),
        estimated_saving_kwh: asNumber(item.estimated_saving_kwh),
      };
    }),
  };
}

function normalizeSustainability(data) {
  const raw = asObject(data);
  return {
    total_kwh: asNumber(raw.total_kwh),
    estimated_cost: asNumber(raw.estimated_cost),
    solar_kwh: asNumber(raw.solar_kwh),
    grid_kwh: asNumber(raw.grid_kwh),
    renewable_share_pct: asNumber(raw.renewable_share_pct),
    estimated_emissions_kg: asNumber(raw.estimated_emissions_kg),
    estimated_emissions_avoided_kg: asNumber(raw.estimated_emissions_avoided_kg),
    note: asString(raw.note, "estimated"),
  };
}

function normalizeForecast(data) {
  const raw = asObject(data);
  return {
    start_date: asString(raw.start_date),
    days: asArray(raw.days).map((entry) => {
      const item = asObject(entry);
      return {
        date: asString(item.date),
        predicted_kwh: asNumber(item.predicted_kwh),
      };
    }),
    total_kwh: asNumber(raw.total_kwh),
    note: asString(raw.note, "estimated"),
  };
}

async function readJson(response, fallback) {
  try {
    const data = await response.json();
    return asObject(data) === data ? data : fallback;
  } catch (err) {
    return fallback;
  }
}

async function fetchEndpoint(path, fallback) {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw new Error(`${path} returned HTTP ${response.status}`);
  }
  return readJson(response, fallback);
}

const formatNumber = (value, digits = 1) =>
  asNumber(value).toLocaleString(undefined, {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });

const formatHour = (value) => `${String(Math.round(asNumber(value))).padStart(2, "0")}:00`;

/* ----------------------------- subcomponents ----------------------------- */

function StatCard({ label, metricKey, value, note }) {
  return (
    <div className="rounded-lg border border-slate-700/60 bg-slate-800/60 p-5 shadow-lg shadow-black/20">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-sm font-medium text-slate-300">{label}</p>
          <p className="mt-1 font-mono text-[11px] uppercase tracking-wider text-emerald-500/70">{metricKey}</p>
        </div>
        <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-emerald-400 shadow-[0_0_10px_rgba(52,211,153,0.8)]" />
      </div>
      <p className="mt-4 text-3xl font-semibold text-white">{value}</p>
      {note ? <p className="mt-2 text-xs text-slate-400">{note}</p> : null}
    </div>
  );
}

function ChartCard({ buildings }) {
  const canvasRef = useRef(null);
  const chartRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const ChartCtor = window.Chart;
    if (!canvas || !ChartCtor) return undefined;

    if (chartRef.current) {
      chartRef.current.destroy();
      chartRef.current = null;
    }

    chartRef.current = new ChartCtor(canvas, {
      type: "bar",
      data: {
        labels: buildings.map((item) => asString(item.building, "Unknown")),
        datasets: [
          {
            label: "Total kWh",
            data: buildings.map((item) => asNumber(item.total_kwh)),
            backgroundColor: "rgba(16, 185, 129, 0.65)",
            hoverBackgroundColor: "rgba(52, 211, 153, 0.85)",
            borderColor: "rgba(16, 185, 129, 1)",
            borderWidth: 1,
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: "#cbd5e1" } },
          tooltip: { callbacks: { label: (context) => ` ${context.parsed.y} kWh` } },
        },
        scales: {
          x: {
            ticks: { color: "#94a3b8" },
            grid: { color: "rgba(148, 163, 184, 0.10)" },
          },
          y: {
            beginAtZero: true,
            ticks: { color: "#94a3b8" },
            grid: { color: "rgba(148, 163, 184, 0.10)" },
            title: { display: true, text: "kWh", color: "#94a3b8" },
          },
        },
      },
    });

    return () => {
      if (chartRef.current) {
        chartRef.current.destroy();
        chartRef.current = null;
      }
    };
  }, [buildings]);

  return (
    <section className="h-full rounded-lg border border-slate-700/60 bg-slate-800/60 p-5 shadow-lg shadow-black/20">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-lg font-semibold text-white">Building-wise usage</h2>
        <span className="font-mono text-[11px] uppercase tracking-wider text-slate-500">summary.buildings</span>
      </div>
      <div className="relative mt-4 h-72">
        <canvas ref={canvasRef} role="img" aria-label="Building-wise energy usage bar chart" />
      </div>
      {buildings.length === 0 ? (
        <p className="mt-2 text-xs text-slate-500">No building usage data available yet.</p>
      ) : null}
    </section>
  );
}

function PredictionCard({ prediction }) {
  const byBuilding = asArray(prediction.by_building);

  return (
    <section className="h-full rounded-lg border border-slate-700/60 bg-slate-800/60 p-5 shadow-lg shadow-black/20">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-white">Next-day prediction</h2>
          <p className="font-mono text-[11px] uppercase tracking-wider text-slate-500">prediction</p>
        </div>
        <span className="rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-300">
          {prediction.note || "estimated"}
        </span>
      </div>

      <div className="mt-4 flex flex-wrap items-end gap-x-6 gap-y-3">
        <div>
          <p className="text-xs uppercase tracking-wider text-slate-400">target_date</p>
          <p className="mt-1 text-lg font-semibold text-white">{prediction.target_date || "—"}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-wider text-slate-400">predicted_kwh</p>
          <p className="mt-1 text-3xl font-semibold text-emerald-300">{formatNumber(prediction.predicted_kwh, 1)}</p>
        </div>
      </div>

      <div className="mt-5 border-t border-slate-700/60 pt-4">
        <p className="mb-3 text-sm font-medium text-slate-300">By building</p>
        {byBuilding.length === 0 ? (
          <p className="text-sm text-slate-400">No per-building prediction available.</p>
        ) : (
          <ul className="grid gap-2 sm:grid-cols-2">
            {byBuilding.map((item, index) => (
              <li key={`${item.building || "building"}-${index}`} className="rounded-md bg-slate-900/50 px-3 py-2">
                <p className="truncate text-sm text-slate-300">{item.building || "Unknown building"}</p>
                <p className="text-base font-semibold text-emerald-300">{formatNumber(item.predicted_kwh, 1)} kWh</p>
              </li>
            ))}
          </ul>
        )}
        <p className="mt-4 text-xs italic text-slate-500">Values shown are estimated, not metered consumption.</p>
      </div>
    </section>
  );
}

function ForecastCard({ forecast }) {
  const days = asArray(forecast.days);
  const maxKwh = Math.max(1, ...days.map((day) => asNumber(asObject(day).predicted_kwh)));

  return (
    <section className="h-full rounded-lg border border-slate-700/60 bg-slate-800/60 p-5 shadow-lg shadow-black/20">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-white">7-day estimated outlook</h2>
          <p className="font-mono text-[11px] uppercase tracking-wider text-slate-500">forecast</p>
        </div>
        <span className="rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-300">
          {forecast.note || "estimated"}
        </span>
      </div>

      <div className="mt-3 flex flex-wrap items-end gap-x-6 gap-y-2">
        <div>
          <p className="text-xs uppercase tracking-wider text-slate-400">start_date</p>
          <p className="mt-1 text-sm font-semibold text-white">{forecast.start_date || "—"}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-wider text-slate-400">7-day total</p>
          <p className="mt-1 text-xl font-semibold text-emerald-300">{formatNumber(forecast.total_kwh, 1)} kWh</p>
        </div>
      </div>

      {days.length === 0 ? (
        <p className="mt-4 text-sm text-slate-400">No 7-day outlook available.</p>
      ) : (
        <ul className="mt-4 space-y-2">
          {days.map((entry, index) => {
            const day = asObject(entry);
            const value = asNumber(day.predicted_kwh);
            return (
              <li key={`${asString(day.date, "day")}-${index}`} className="flex items-center gap-3">
                <span className="w-24 shrink-0 font-mono text-xs text-slate-400">{asString(day.date, "—")}</span>
                <div className="h-2 flex-1 overflow-hidden rounded-full bg-slate-900/70">
                  <div
                    className="h-full rounded-full bg-emerald-500/70"
                    style={{ width: `${Math.max(2, (value / maxKwh) * 100)}%` }}
                  />
                </div>
                <span className="w-20 shrink-0 text-right font-mono text-xs text-emerald-300">
                  {formatNumber(value, 1)} kWh
                </span>
              </li>
            );
          })}
        </ul>
      )}
      <p className="mt-4 text-xs italic text-slate-500">
        Day-by-day extrapolation: repeats the last day&apos;s schedules and temperature, so later days are rougher estimates.
      </p>
    </section>
  );
}

function AnomaliesTable({ anomalies }) {
  const rows = asArray(anomalies.anomalies);

  return (
    <section className="rounded-lg border border-slate-700/60 bg-slate-800/60 p-5 shadow-lg shadow-black/20">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-lg font-semibold text-white">Possible wastage / anomalies</h2>
        <span className="font-mono text-[11px] uppercase tracking-wider text-slate-500">anomalies.anomalies</span>
      </div>

      {rows.length === 0 ? (
        <p className="mt-4 rounded-md border border-slate-700/60 bg-slate-900/40 px-4 py-6 text-center text-sm text-slate-400">
          No possible wastage detected
        </p>
      ) : (
        <div className="mt-4 overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-700 text-left text-sm">
            <thead className="bg-slate-900/50 text-xs uppercase tracking-wider text-slate-400">
              <tr>
                <th className="px-3 py-2">building</th>
                <th className="px-3 py-2">timestamp</th>
                <th className="px-3 py-2">kwh</th>
                <th className="px-3 py-2">reason</th>
                <th className="px-3 py-2">status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/60">
              {rows.map((entry, index) => {
                const item = asObject(entry);
                return (
                  <tr key={`${item.timestamp || "anomaly"}-${index}`} className="text-slate-200">
                    <td className="px-3 py-2 font-medium">{asString(item.building, "—")}</td>
                    <td className="px-3 py-2 font-mono text-xs">{asString(item.timestamp, "—")}</td>
                    <td className="px-3 py-2">{formatNumber(item.kwh, 2)}</td>
                    <td className="px-3 py-2 text-slate-300">{asString(item.reason, "—")}</td>
                    <td className="px-3 py-2">
                      <span className="rounded-full bg-amber-500/15 px-2 py-0.5 text-xs font-medium text-amber-300">
                        {asString(item.status, "possible")}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

function RecommendationsList({ recommendations }) {
  const items = asArray(recommendations.recommendations);

  return (
    <section className="rounded-lg border border-slate-700/60 bg-slate-800/60 p-5 shadow-lg shadow-black/20">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-lg font-semibold text-white">Optimization recommendations</h2>
        <span className="font-mono text-[11px] uppercase tracking-wider text-slate-500">recommendations</span>
      </div>

      {items.length === 0 ? (
        <p className="mt-4 rounded-md border border-slate-700/60 bg-slate-900/40 px-4 py-6 text-center text-sm text-slate-400">
          No recommendations available yet
        </p>
      ) : (
        <ul className="mt-4 grid gap-3 md:grid-cols-2">
          {items.map((entry, index) => {
            const item = asObject(entry);
            return (
              <li key={`${item.building || "rec"}-${index}`} className="rounded-lg border border-emerald-500/20 bg-slate-900/40 p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="font-semibold text-emerald-300">{asString(item.building, "Unknown building")}</p>
                  <span className="rounded-full bg-emerald-500/10 px-2 py-0.5 font-mono text-xs text-emerald-300/90">
                    {asString(item.time_slot, "—")}
                  </span>
                </div>
                <p className="mt-3 text-sm font-medium text-white">{asString(item.action, "—")}</p>
                <p className="mt-1 text-xs leading-relaxed text-slate-400">{asString(item.rationale, "—")}</p>
                <p className="mt-3 text-xs text-slate-400">
                  estimated_saving_kwh:{" "}
                  <span className="font-semibold text-emerald-300">{formatNumber(item.estimated_saving_kwh, 2)}</span>
                </p>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}

function SustainabilityCard({ sustainability }) {
  return (
    <section className="rounded-lg border border-slate-700/60 bg-slate-800/60 p-5 shadow-lg shadow-black/20">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-lg font-semibold text-white">Sustainability report</h2>
        <span className="font-mono text-[11px] uppercase tracking-wider text-slate-500">sustainability</span>
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <div className="rounded-md border border-slate-700/60 bg-slate-900/40 p-3">
          <p className="text-xs uppercase tracking-wider text-slate-400">total_kwh</p>
          <p className="mt-1 text-lg font-semibold text-white">{formatNumber(sustainability.total_kwh, 1)} kWh</p>
        </div>
        <div className="rounded-md border border-slate-700/60 bg-slate-900/40 p-3">
          <p className="text-xs uppercase tracking-wider text-slate-400">estimated_cost</p>
          <p className="mt-1 text-lg font-semibold text-white">{formatNumber(sustainability.estimated_cost, 2)} INR</p>
        </div>
        <div className="rounded-md border border-slate-700/60 bg-slate-900/40 p-3">
          <p className="text-xs uppercase tracking-wider text-slate-400">renewable_share_pct</p>
          <p className="mt-1 text-lg font-semibold text-emerald-300">{formatNumber(sustainability.renewable_share_pct, 1)}%</p>
        </div>
        <div className="rounded-md border border-slate-700/60 bg-slate-900/40 p-3">
          <p className="text-xs uppercase tracking-wider text-slate-400">solar_kwh</p>
          <p className="mt-1 text-lg font-semibold text-white">{formatNumber(sustainability.solar_kwh, 1)} kWh</p>
        </div>
        <div className="rounded-md border border-slate-700/60 bg-slate-900/40 p-3">
          <p className="text-xs uppercase tracking-wider text-slate-400">grid_kwh</p>
          <p className="mt-1 text-lg font-semibold text-white">{formatNumber(sustainability.grid_kwh, 1)} kWh</p>
        </div>
        <div className="rounded-md border border-slate-700/60 bg-slate-900/40 p-3">
          <p className="text-xs uppercase tracking-wider text-slate-400">estimated_emissions_kg</p>
          <p className="mt-1 text-lg font-semibold text-rose-400">{formatNumber(sustainability.estimated_emissions_kg, 1)} kg CO2e</p>
        </div>
        <div className="rounded-md border border-slate-700/60 bg-slate-900/40 p-3">
          <p className="text-xs uppercase tracking-wider text-slate-400">estimated_emissions_avoided_kg</p>
          <p className="mt-1 text-lg font-semibold text-emerald-400">{formatNumber(sustainability.estimated_emissions_avoided_kg, 1)} kg CO2e</p>
        </div>
      </div>

      <p className="mt-4 text-xs italic text-slate-500">
        All values are estimated. Emission factor: 0.82 kg CO2/kWh. Solar generation reduces grid draw and avoided emissions.
      </p>
    </section>
  );
}

function UploadCard({ uploadMessage, uploading, onUpload }) {
  const [file, setFile] = useState(null);
  const inputRef = useRef(null);
  const messageIsError = /fail|error|choose/i.test(uploadMessage);

  const handleSubmit = async (event) => {
    event.preventDefault();
    const ok = await onUpload(file);
    if (ok) {
      setFile(null);
      if (inputRef.current) inputRef.current.value = "";
    }
  };

  return (
    <section className="rounded-lg border border-slate-700/60 bg-slate-800/60 p-5 shadow-lg shadow-black/20">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-lg font-semibold text-white">Upload energy data</h2>
          <p className="text-xs text-slate-400">POST /api/upload · multipart field "file"</p>
        </div>
        <span className="font-mono text-[11px] uppercase tracking-wider text-emerald-500/70">.csv</span>
      </div>

      <form className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center" onSubmit={handleSubmit}>
        <input
          ref={inputRef}
          type="file"
          accept=".csv"
          onChange={(event) => setFile(asArray(event.target.files)[0] || null)}
          className="block w-full cursor-pointer rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2 text-sm text-slate-300 file:mr-3 file:rounded file:border-0 file:bg-emerald-500/15 file:px-3 file:py-1 file:text-emerald-300 hover:border-emerald-500/50 focus:outline-none focus:ring-2 focus:ring-emerald-500/40"
        />
        <button
          type="submit"
          disabled={uploading}
          className="shrink-0 rounded-md bg-emerald-500 px-5 py-2 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-400 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {uploading ? "Uploading…" : "Upload CSV"}
        </button>
      </form>

      <p role="status" className={`mt-3 text-sm ${messageIsError ? "text-amber-300" : "text-slate-400"}`}>
        {uploadMessage || "Choose a CSV file to refresh the dashboard."}
      </p>
    </section>
  );
}

function LoadingState() {
  return (
    <div className="mt-6 flex min-h-[18rem] flex-col items-center justify-center gap-3 rounded-lg border border-slate-700/60 bg-slate-800/40">
      <div className="h-8 w-8 animate-spin rounded-full border-2 border-slate-600 border-t-emerald-400" />
      <p className="text-sm text-slate-300">Loading dashboard data…</p>
    </div>
  );
}

/* ---------------------------------- App ---------------------------------- */

function App() {
  const [summary, setSummary] = useState(EMPTY_SUMMARY);
  const [prediction, setPrediction] = useState(EMPTY_PREDICTION);
  const [anomalies, setAnomalies] = useState(EMPTY_ANOMALIES);
  const [recommendations, setRecommendations] = useState(EMPTY_RECOMMENDATIONS);
  const [sustainability, setSustainability] = useState(EMPTY_SUSTAINABILITY);
  const [forecast, setForecast] = useState(EMPTY_FORECAST);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [uploadMessage, setUploadMessage] = useState("");
  const [uploading, setUploading] = useState(false);
  const mountedRef = useRef(true);

  async function loadAll() {
    if (mountedRef.current) {
      setLoading(true);
      setError("");
    }

    const results = await Promise.allSettled(
      ENDPOINTS.map((path, index) => fetchEndpoint(path, FALLBACKS[index]))
    );
    if (!mountedRef.current) return;

    const valueAt = (index) =>
      results[index].status === "fulfilled" ? results[index].value : FALLBACKS[index];

    setSummary(normalizeSummary(valueAt(0)));
    setPrediction(normalizePrediction(valueAt(1)));
    setAnomalies(normalizeAnomalies(valueAt(2)));
    setRecommendations(normalizeRecommendations(valueAt(3)));
    setSustainability(normalizeSustainability(valueAt(4)));
    setForecast(normalizeForecast(valueAt(5)));

    const failed = results
      .map((result, index) => {
        if (result.status !== "rejected") return null;
        const reason = result.reason && result.reason.message ? result.reason.message : "request failed";
        return `${ENDPOINTS[index]} (${reason})`;
      })
      .filter(Boolean);

    if (failed.length > 0) {
      setError(`Could not load: ${failed.join(", ")}. Showing available data.`);
    }
    setLoading(false);
  }

  useEffect(() => {
    mountedRef.current = true;
    loadAll();
    return () => {
      mountedRef.current = false;
    };
  }, []);

  async function handleUpload(file) {
    if (!file) {
      setUploadMessage("Choose a CSV file first.");
      return false;
    }

    setUploading(true);
    setUploadMessage("Uploading…");
    try {
      const formData = new FormData();
      formData.append("file", file);
      const response = await fetch(`${API_BASE}/upload`, { method: "POST", body: formData });
      if (!response.ok) {
        throw new Error(`upload returned HTTP ${response.status}`);
      }

      const data = await readJson(response, {});
      const rows = asNumber(data.rows);
      const buildings = asArray(data.buildings);
      const message = asString(data.message, "Upload complete");
      setUploadMessage(
        `${message} · ${rows} rows · ${buildings.length} building${buildings.length === 1 ? "" : "s"}.`
      );

      await loadAll();
      return true;
    } catch (err) {
      setUploadMessage(`Upload failed: ${(err && err.message) || "unknown error"}`);
      return false;
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        <header className="mb-6 border-b border-slate-800 pb-5">
          <div className="flex items-center gap-3">
            <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-500/15 text-xl text-emerald-300">
              ⚡
            </span>
            <h1 className="text-3xl font-bold tracking-tight text-white">EnergiSense</h1>
          </div>
          <p className="mt-2 text-sm text-slate-300">
            AI-Based Energy Demand Prediction, Wastage Detection and Renewable Energy Optimization
          </p>
        </header>

        {error ? (
          <div
            role="alert"
            className="mb-4 rounded-lg border border-amber-500/40 bg-amber-500/10 px-4 py-3 text-sm text-amber-200"
          >
            {error}
          </div>
        ) : null}

        <UploadCard uploadMessage={uploadMessage} uploading={uploading} onUpload={handleUpload} />

        {loading ? (
          <LoadingState />
        ) : (
          <main className="mt-6 space-y-6">
            <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              <StatCard
                label="Total energy"
                metricKey="total_kwh"
                value={`${formatNumber(summary.total_kwh, 1)} kWh`}
              />
              <StatCard
                label="Estimated cost"
                metricKey="estimated_cost"
                value={formatNumber(summary.estimated_cost, 2)}
                note="Estimated from metered consumption"
              />
              <StatCard
                label="Peak hour"
                metricKey="peak_hour"
                value={formatHour(summary.peak_hour)}
                note="Highest-demand hour of day"
              />
            </section>

            <section className="grid gap-6 lg:grid-cols-5">
              <div className="lg:col-span-3">
                <ChartCard buildings={summary.buildings} />
              </div>
              <div className="lg:col-span-2">
                <PredictionCard prediction={prediction} />
              </div>
            </section>

            <AnomaliesTable anomalies={anomalies} />
            <section className="grid gap-6 lg:grid-cols-5">
              <div className="lg:col-span-2">
                <ForecastCard forecast={forecast} />
              </div>
              <div className="lg:col-span-3">
                <SustainabilityCard sustainability={sustainability} />
              </div>
            </section>
            <RecommendationsList recommendations={recommendations} />
          </main>
        )}

        <footer className="mt-8 border-t border-slate-800 pt-4 text-xs text-slate-500">
          EnergiSense MVP · API at {API_BASE}
        </footer>
      </div>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
