# Architecture

Orbitrack is deliberately small: one Python process (API + static UI) and one React single-page app. Everything runs in a single container with a SQLite file as its only state.

## Data flow

1. **Updater** (`backend/app/updater.py`) runs in the API process. On startup and then hourly it checks every auto-refresh group; groups older than `TLE_REFRESH_HOURS` are downloaded from CelesTrak (`/NORAD/elements/gp.php?GROUP=<id>&FORMAT=JSON`), one at a time with a short pause.
2. Element sets are normalised to **OMM dictionaries** (`app/orbit/elements.py`) and stored in SQLite (`app/store.py`) — tables `satellites`, `groups`, `group_members`. Group refreshes replace the group's membership; satellites left in no group are pruned.
3. The **browser** asks for the element sets of the groups the user enabled (`GET /satellites/elements`). A **Web Worker** (`frontend/src/lib/propagator.worker.ts`) turns them into SGP4 records with satellite.js and, on request, returns a `Float64Array` of Earth-fixed positions for a given time.
4. **GlobeView** (`frontend/src/globe/GlobeView.tsx`) asks the worker for positions at Cesium's current clock time on every frame (requests are coalesced, so the worker is never flooded), and updates a `PointPrimitiveCollection`. The selected satellite is a Cesium entity whose position is computed on the main thread, plus orbit / ground track / footprint overlays recomputed every 20 s of simulated time.
5. **Pass predictions** are computed by the server with Skyfield's `find_events` (accurate root-finding), because they need a multi-day search that is wasteful to do in the browser.

## Why these choices

| Choice | Reason |
| --- | --- |
| OMM instead of TLE internally | TLE cannot represent catalog numbers ≥ 100000 (≥ 340000 even with Alpha-5); CelesTrak ran out of 5-digit numbers in July 2026. OMM JSON is also what CelesTrak recommends. |
| Client-side propagation | Smooth animation at any time warp, no server load per frame, works for ~10k satellites. |
| Server-side passes & API | Reusable by scripts and other apps; Skyfield gives robust event finding. |
| SQLite | Zero configuration, a single file in a volume, plenty fast for tens of thousands of rows. |
| CesiumJS | 3D globe, 2D map and Columbus view in one library, with built-in clock/timeline widgets for time travel. Bundled Natural Earth imagery works offline and needs no token. |
| Single container | `docker compose up` is all a self-hoster needs; FastAPI serves the built UI. |

## Extension points

- **More CelesTrak groups in the UI catalog** – add a `GroupInfo` to `KNOWN_GROUPS` in `backend/app/orbit/catalog.py`.
- **Operator detection** – add a regex to `OPERATOR_RULES` in the same file (first match wins), or enable `SATCAT_ENRICH`.
- **A new data source** (e.g. Space-Track, SatNOGS DB, your own feed) – write a client in `backend/app/sources/` that returns OMM dictionaries (use `normalize_omm` / `parse_elements`), then call `store.upsert_elements(records, group_id, source=...)` from the updater or a new endpoint.
- **A new UI language** – copy the `en` dictionary in `frontend/src/i18n/index.tsx`, translate it, add it to `LANGUAGES` and `LOCALES`, and add a `README.<lang>.md`.
- **New overlays on the globe** – extend `updateOverlays` in `GlobeView.tsx`; keep the maths in `src/lib/orbit.ts` (pure, testable, no Cesium imports).
- **New API endpoints** – add a route in `backend/app/api.py`, a response model in `schemas.py`, and tests in `backend/tests/test_api.py`.

## Coordinate frames

- SGP4 outputs TEME. The server converts with Skyfield (TEME → GCRS/ITRS → WGS84). The browser uses satellite.js `eciToEcf` with GMST, which treats TEME as ECI — the difference (well under 1 km) is negligible next to SGP4's own error.
- The orbit ring drawn for the selected satellite is the inertial orbit rotated into the Earth-fixed frame of the current instant, so it appears as a closed ellipse; the ground track uses the actual Earth rotation at each sample.
