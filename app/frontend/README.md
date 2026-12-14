# EnergiSense Frontend

No-build static frontend: React 18 UMD + Babel Standalone + Tailwind Play CDN + Chart.js UMD.

## Run

From `app/frontend`:

```bash
python3 -m http.server 3000
```

Open <http://localhost:3000>.

The API must be running at `http://localhost:8000` (e.g. `uvicorn app.backend.main:app --reload --port 8000` from the project root). Backend CORS is `*`.

All libraries are loaded from CDNs, so an internet connection is needed on first load (and whenever the browser cache is cleared). No `npm install` or build step is required.
