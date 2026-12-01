<div align="center">

# 🛰️ Orbitrack

**Open-source, self-hosted, real-time satellite tracker** — 3D globe, 2D map, orbits, ground tracks, pass predictions and a REST API.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-3776AB)
![Node](https://img.shields.io/badge/node-22-339933)
![Docker](https://img.shields.io/badge/docker-compose-2496ED)

**English** · [Português](README.pt-BR.md) · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md)

![Orbitrack screenshot](docs/screenshot.png)

</div>

## Contents

- [Features](#features)
- [Quick start (Docker)](#quick-start-docker)
- [Using the web app](#using-the-web-app)
- [Configuration](#configuration)
- [REST API](#rest-api)
- [Data sources and accuracy](#data-sources-and-accuracy)
- [Local development](#local-development)
- [Architecture](#architecture)
- [Contributing](#contributing)
- [License and credits](#license-and-credits)

## Editions: Web and Windows desktop

Orbitrack is available in **both editions in this repository**:

| Edition | Directory | Start / install |
|---|---|---|
| **Web** | [Repository root](./) | Self-host with `docker compose up --build -d` (see [Quick start](#quick-start-docker)) |
| **Windows desktop** | [desktop/](desktop/) | Download the compiled Windows artifact from [GitHub Actions](../../actions/workflows/orbitwatch-desktop.yml) or [build the portable EXE](desktop/README.md) |

The Windows desktop edition packages a local **PySide6 + QtWebEngine** app with a bundled 3D globe, SGP4/SDP4 orbital propagation, an offline demonstration catalog, local TLE cache, optional CelesTrak refresh, and manual import. After packaging it requires no local web server. The [desktop README](desktop/README.md) contains five-language documentation, Windows build requirements and instructions. The original web edition remains available and unchanged.

> **Windows binary:** The GitHub Actions build has successfully produced the `OrbitWatchDesktop.exe` artifact; installers and signed builds are not currently provided. For a permanent GitHub Release, create a desktop release tag as documented in the desktop README.

## Features

- **Interactive 3D globe and 2D map** (CesiumJS): switch between 3D, 2D and Columbus view; day/night shading.
- **Real-time positions** of thousands of satellites, propagated with **SGP4/SDP4** in a Web Worker (satellite.js) so the UI stays smooth even with the full Starlink constellation.
- For the selected satellite: **orbit**, past/future **ground track**, **coverage footprint**, a line of sight to your location, and a "follow" camera.
- **Details panel**: latitude, longitude, altitude, speed, sunlight/eclipse, period, apogee, perigee, inclination, eccentricity, element-set age, operator, groups and TLE export.
- **Your location** (browser geolocation, click on the globe, or manual coordinates): azimuth, elevation, range and **upcoming passes** (rise, culmination, set, duration); click a pass to jump to it.
- **Time control**: live mode, pause, fast-forward and rewind (up to 1 h per second, both directions), timeline scrubbing and "go to date".
- **Search and filters** by name, NORAD ID, international designator, group/category and operator; matches outside the loaded groups are found in the server catalog.
- **Automatic data updates** from [CelesTrak](https://celestrak.org) (stations, brightest, GPS, Galileo, GLONASS, BeiDou, weather, science, amateur, Starlink… any group can be added), cached locally in SQLite, so the app keeps working offline.
- **Manual upload** of TLE (2- or 3-line), OMM JSON or OMM CSV, and **one-click import** of any CelesTrak group.
- **Future-proof catalog numbers**: data is handled as CCSDS OMM, so 6-digit NORAD IDs (assigned since July 2026, which no longer fit the TLE format) are supported.
- **REST API** with OpenAPI/Swagger docs: positions (one or many), ground tracks, passes, element sets, search.
- **Responsive UI**, light/dark theme, and an interface in **5 languages** (English, Português, Español, Français, Русский).
- **Pre-loaded demo catalog** (~57 well-known satellites) so you see something on the very first start, even without Internet.
- One container, one command: `docker compose up`.

## Quick start (Docker)

Requirements: [Docker](https://docs.docker.com/get-docker/) with the Compose plugin.

```bash
git clone https://github.com/RegulusAnon/orbitrack.git
cd orbitrack
docker compose up -d
```

Open **http://localhost:8080**. The API documentation is at **http://localhost:8080/docs**.

On first start the bundled demo catalog is shown immediately; within a minute the server downloads current element sets from CelesTrak and replaces it. Data is kept in the `orbitrack-data` Docker volume.

Optional configuration:

```bash
cp .env.example .env   # edit, then:
docker compose up -d   # re-create the container with the new settings
```

Useful commands: `docker compose logs -f`, `git pull && docker compose up -d --build` (update), `docker compose down` (stop).

Without Compose:

```bash
docker build -t orbitrack .
docker run -d -p 8080:8000 -v orbitrack-data:/data --name orbitrack orbitrack
```

## Using the web app

| Where | What you can do |
| --- | --- |
| **Satellites** tab | Search by name / NORAD ID / operator, turn groups on and off, filter by operator, click a satellite to select it. |
| **Location** tab | Use your device location, pick a point on the globe, or type coordinates. Stored only in your browser. |
| **Data** tab | Import a CelesTrak group (e.g. `oneweb`, `geo`, `iridium-NEXT`), upload TLE/OMM text or files, refresh or delete groups. |
| **Settings** tab | Language, theme, satellite names, day/night shading, orbit / ground track / footprint overlays. |
| Top bar | **Live** button, current simulation time (click to jump to a date), pause and time warp (◀ = backwards). |
| Bottom | Cesium clock and timeline: drag to scrub through time; buttons for home view and 3D/2D/Columbus modes. |
| Details panel | Live state, look angles from your location, orbit parameters, upcoming passes (click one to jump to it), *Follow* and *Copy TLE*. |

Point colours: **LEO** (cyan), **MEO** (yellow), **GEO** (orange), **HEO** (pink). The selected satellite is shareable through the URL (`?sat=25544`).

### Example: track the ISS and see when it flies over you

1. Open the **Location** tab and click *Use my location* (or type e.g. `-23.55`, `-46.63`).
2. In the **Satellites** tab search for `ISS` and click it.
3. The details panel lists the next passes; click one, then use **10×** to watch it cross your sky.

### Example: upload your own element sets

Paste this into **Data → Upload TLE / OMM** (group name `my-sats`):

```
ISS (ZARYA)
1 25544U 98067A   19343.69339541  .00001764  00000-0  38792-4 0  9991
2 25544  51.6439 211.2001 0007417  17.6667  85.6398 15.50103472202482
```

More samples are in [`examples/`](examples).

## Configuration

All settings are environment variables (or entries in `.env`). See [`.env.example`](.env.example) for the full, commented list.

| Variable | Default | Description |
| --- | --- | --- |
| `ORBITRACK_PORT` | `8080` | Host port published by Docker Compose. |
| `CELESTRAK_GROUPS` | `stations,visual,gps-ops,galileo,glo-ops,beidou,weather,science,amateur,starlink` | CelesTrak groups downloaded and kept up to date. |
| `TLE_REFRESH_HOURS` | `12` | Refresh interval (minimum 2 h, per CelesTrak usage policy). |
| `FETCH_ON_STARTUP` | `true` | Download stale groups when the server starts. |
| `DEFAULT_GROUPS` | `stations,visual` | Groups shown on the globe on a user's first visit. |
| `PRELOAD_DEMO` | `true` | Load the bundled demo catalog when the cache is empty. |
| `ADMIN_TOKEN` | *(empty)* | If set, upload/import/refresh/delete require `Authorization: Bearer <token>`. **Set it on public servers.** |
| `IMAGERY_PROVIDER` | `naturalearth` | Base map: `naturalearth` (bundled, offline), `osm`, `custom` or `ion`. |
| `IMAGERY_URL` / `IMAGERY_CREDIT` | *(empty)* | XYZ tile URL template and attribution for `custom`. |
| `CESIUM_ION_TOKEN` | *(empty)* | Only for `IMAGERY_PROVIDER=ion` (Bing imagery via Cesium ion). |
| `SATCAT_ENRICH` | `false` | Add owner/type/launch date from the CelesTrak SATCAT CSV. |
| `CORS_ORIGINS` | `*` | Allowed origins for the API. |
| `DATA_DIR` | `/data` (Docker) | Location of the SQLite cache. |
| `LOG_LEVEL` | `INFO` | Python log level. |

> **Note on `osm`:** the public OpenStreetMap tile servers have a [usage policy](https://operations.osmfoundation.org/policies/tiles/) that forbids heavy use. For busy installations use your own tile server with `custom`.

## REST API

Base path: `/api/v1`. Interactive docs: `/docs` (Swagger UI) and `/redoc`. Times are ISO 8601 (UTC if no zone is given).

| Method & path | Description |
| --- | --- |
| `GET /health` | Status, version, number of satellites. |
| `GET /satellites?q=&group=&operator=&limit=&offset=` | Search the catalog. |
| `GET /satellites/elements?group=&ids=` | Full OMM element sets (for client-side propagation). |
| `GET /satellites/{norad_id}` | Metadata, elements, derived orbit parameters, TLE. |
| `GET /satellites/{norad_id}/tle` | Element set as 3-line TLE text. |
| `GET /satellites/{norad_id}/position?time=&lat=&lon=&alt_m=` | Position/velocity (geodetic, ECEF, ECI) and look angles. |
| `GET /positions?ids=25544,20580&group=&time=` | Positions of many satellites at once. |
| `GET /satellites/{norad_id}/track?start=&minutes=&step=` | Ground track. |
| `GET /satellites/{norad_id}/passes?lat=&lon=&alt_m=&days=&min_elevation=` | Pass predictions. |
| `GET /groups`, `GET /groups/catalog`, `GET /operators` | Cached groups, importable CelesTrak groups, operators. |
| `POST /groups/import` `{"group": "oneweb"}` | Import a CelesTrak group 🔒 |
| `POST /groups/{id}/refresh`, `DELETE /groups/{id}` | Refresh / delete a group 🔒 |
| `POST /elements` (multipart: `text` or `file`, `group`) | Upload TLE / OMM JSON / OMM CSV 🔒 |

🔒 = requires `ADMIN_TOKEN` when it is configured.

```bash
# Where is the ISS now, and is it above the horizon in São Paulo?
curl "http://localhost:8080/api/v1/satellites/25544/position?lat=-23.55&lon=-46.63"

# Next ISS passes above 20° over Paris in the coming 3 days
curl "http://localhost:8080/api/v1/satellites/25544/passes?lat=48.85&lon=2.35&days=3&min_elevation=20"

# Positions of all GPS satellites at a given time
curl "http://localhost:8080/api/v1/positions?group=gps-ops&time=2026-12-24T18:00:00Z"

# Upload a TLE file into the group "my-sats"
curl -F group=my-sats -F file=@examples/sample-tle.txt http://localhost:8080/api/v1/elements
```

Python and JavaScript clients are in [`examples/`](examples); more detail in [`docs/API.md`](docs/API.md).

## Data sources and accuracy

- **Element sets** come from [CelesTrak](https://celestrak.org/NORAD/elements/) (public GP data from the US Space Force), fetched in OMM JSON format. Please respect the [CelesTrak usage policy](https://celestrak.org/usage-policy.php): Orbitrack never downloads the same group more than once every 2 hours.
- **Propagation** uses SGP4/SDP4: [satellite.js](https://github.com/shashwatak/satellite-js) in the browser, [python-sgp4](https://github.com/brandon-rhodes/python-sgp4) + [Skyfield](https://rhodesmill.org/skyfield/) on the server (passes, API). SGP4 accuracy is typically around a kilometre near the element epoch and degrades by a few km per day; it is great for visualisation and pass planning, **not** for collision avoidance or precision pointing.
- The **demo catalog** is synthetic: orbits are representative of each real satellite (altitude, inclination) but positions are *not* real. It is labelled "demo" in the UI and replaced automatically by live data. Regenerate it with `make demo-catalog`.

## Local development

Requirements: Python 3.11+, Node.js 22+.

```bash
make install    # creates .venv and installs backend + frontend dependencies
make dev-api    # FastAPI on http://localhost:8000 (auto-reload)
make dev-web    # Vite on http://localhost:5173 (proxies /api to :8000)
make test       # pytest + vitest
make lint       # ruff + TypeScript type check
```

Without `make`:

```bash
python3 -m venv .venv && .venv/bin/pip install -r backend/requirements-dev.txt
cd backend && ../.venv/bin/uvicorn app.main:app --reload        # terminal 1
cd frontend && npm ci && npm run dev                             # terminal 2
```

To serve the built UI from the API (like the container does): `npm run build` in `frontend/`, then start the API with `STATIC_DIR=../frontend/dist`.

## Architecture

```
┌──────────── Browser ────────────┐        ┌──────────── Server (one container) ────────────┐
│ React UI  ── CesiumJS globe      │  HTTP  │ FastAPI  /api/v1  (+ serves the built UI)       │
│    │                             │ ◀────▶ │   ├─ Skyfield/SGP4: positions, tracks, passes  │
│    └─ Web Worker: satellite.js   │        │   ├─ SQLite cache (groups, OMM element sets)   │
│       SGP4 for every satellite   │        │   └─ Updater ── CelesTrak (every N hours)      │
└──────────────────────────────────┘        └─────────────────────────────────────────────────┘
```

```
backend/            FastAPI app (Python)
  app/api.py          REST routes
  app/orbit/          element parsing (TLE/OMM), SGP4 propagation, passes, catalog of groups/operators
  app/sources/        CelesTrak client
  app/store.py        SQLite repository
  app/updater.py      periodic refresh + demo catalog
  tests/              pytest suite
frontend/           React + TypeScript + Vite
  src/globe/          CesiumJS view
  src/lib/            orbit maths, worker propagation, formatting
  src/components/     panels (satellites, details, location, data, settings, time bar)
  src/i18n/           translations (en, pt, es, fr, ru)
scripts/            demo catalog generator
examples/           sample TLE/OMM files and API clients
docs/               API reference, architecture notes, screenshot
```

Read [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for design decisions and extension points (new data sources, groups, operators, languages).

## Contributing

Contributions are welcome — bug reports, features, translations and documentation. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Security issues: see [SECURITY.md](SECURITY.md).

## License and credits

Orbitrack is released under the [MIT License](LICENSE).

It builds on excellent open-source work: [CesiumJS](https://cesium.com/platform/cesiumjs/) (Apache-2.0), [satellite.js](https://github.com/shashwatak/satellite-js) (MIT), [Skyfield](https://rhodesmill.org/skyfield/) and [python-sgp4](https://github.com/brandon-rhodes/python-sgp4) (MIT), [FastAPI](https://fastapi.tiangolo.com/) (MIT), [React](https://react.dev/) (MIT) and [Vite](https://vite.dev/) (MIT). Base map: Natural Earth II (public domain). Orbital data: [CelesTrak](https://celestrak.org) by Dr. T.S. Kelso.
