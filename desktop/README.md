# 🛰 OrbitWatch Desktop — Open-source satellite tracker for Windows

**Languages:** [Português](README.md) · [English](docs/README.en.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md) · [Русский](docs/README.ru.md)

**Powered by Pantheon Team @ 2026** · MIT License · Version 1.0.0

OrbitWatch Desktop is a **self-contained Windows x64 application** for interactive Earth orbit visualization. No account, internet connection or backend server is required to open the bundled 3D globe and offline demonstration data. When connected, it can download current orbital elements from CelesTrak and cache them for later offline use. **Positions are SGP4/SDP4 predictions from element sets, not instantaneous telemetry.**

> **Download**: On a GitHub repository that has built this source, open **Releases** and download `OrbitWatchDesktop.exe`. If no Release is available, use the build procedure below. The ZIP of source code does not contain a compiled EXE.

## Capabilities

- Interactive **3D Earth**, satellite markers, selected orbit and Earth-fixed **ground track**; clickable satellites, zoom and drag.
- Position, WGS84 altitude, ECI speed, inclination, orbital period, ground latitude/longitude; warning when orbital elements are stale.
- Predicted pass windows (rise/peak/set at **10° elevation**) over 48 hours for custom observer coordinates; the numerical pass finder samples satellite.js and interpolates threshold crossings. Times are approximate.
- Real-time clock or **±24 h** time-slider; multiple satellites visible (up to 1,200 at a time for performance).
- Name/NORAD ID, category/group, and **heuristically inferred operator** filters.
- Official **CelesTrak GP/OMM CSV** updates, in allowed groups (stations, GPS, Starlink, weather, science, etc.), automatically for selected groups or on demand. OMM/CSV handles NORAD IDs with more than five digits. Legacy TLE 2LE/3LE import supported with checksum validation.
- Durable local JSON cache in Windows AppData; bundled historical and **clearly labeled synthetic** examples; no web server or account.
- Light/dark mode; exact required attribution in the main screen and import panel.

## Requirements

**To run the EXE:** Windows 10/11 **x64**, a working GPU/WebGL driver and enough disk space for the QtWebEngine/Chromium runtime unpacked by the PyInstaller one-file executable. The application contains its Python/Qt/JS runtime. Internet is **optional** (necessary only for fetching fresh orbital elements). On first launch, antivirus reputation warnings may appear for unsigned independently built programs.

**To build:** Windows 10/11 x64, **Python 3.12 x64** (with pip/venv), **Node.js 22** and npm, PowerShell, network access for the initial dependency installation, and optionally Git. Build dependencies: PySide6, PyInstaller, Vite, Three.js and satellite.js. A **Windows EXE must be built on Windows**, not cross-compiled from Linux.

## Build an `.exe` — one command

From the project root in **PowerShell**:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build.ps1
```

This creates the Python virtual environment, installs Python and npm dependencies, builds the entirely local frontend, runs tests and produces:

```text
dist\OrbitWatchDesktop.exe
```

The EXE is **single-file for distribution**; when launched PyInstaller extracts embedded Qt libraries and UI assets to a temporary directory. QtWebEngine makes the binary relatively large, and extraction can make the first launch slower. An unsigned build is not equivalent to a trusted signed installer. Check the build log, smoke-test on a clean Windows 10/11 x64 machine and sign the binary before production distribution.

### Manual build

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
cd frontend
npm install
npm run check
npm run build
cd ..
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --onefile --name OrbitWatchDesktop --icon assets/orbitwatch.ico --paths . --add-data "ui-dist;ui-dist" --add-data "assets;assets" native/app.py
```

**Developer run (after building frontend):**

```powershell
.\.venv\Scripts\python.exe -m native.app
```

## Installing and using

1. Download or build `OrbitWatchDesktop.exe`, optionally copy it to a user folder (for example `%USERPROFILE%\Apps\OrbitWatch\`). No installer or administrator privileges are required by default.
2. Double-click the executable. The offline example catalog loads immediately; **synthetic examples are not real satellites**, and the historical ISS element set is too old for current tracking.
3. Select **CelesTrak → Stations / GPS / Starlink → Update** to fetch current OMM elements when connected. Initial download may be slow; the last valid cached data is retained on failure.
4. Select a satellite in the left list or click it on the globe; inspect position, orbit and ground track. Enter observer latitude/longitude and click **Apply location** for predicted passes.
5. Drag the time slider for ±24 hours, or click **Now** for real time. Toggle the theme in the upper right.
6. Use **Import TLE** to paste a 2-line/3-line set or open a local `.tle`/`.txt` file. Manual TLEs supersede matching catalog entries locally.

**Examples:** Rio de Janeiro (`-22.9068`, `-43.1729`), Madrid (`40.4168`, `-3.7038`), Sydney (`-33.8688`, `151.2093`). These are merely example observer points. The application does not upload observer coordinates to CelesTrak.

## Cache and configuration

Configuration and downloaded elements live under Windows **AppData** using `QStandardPaths.AppDataLocation` (typically `%APPDATA%\Pantheon Team\OrbitWatch Desktop\`; the exact location may vary with Qt/Windows configuration). Files are `settings.json` and `catalog.json`. To use a separate location, set `ORBITWATCH_DATA_DIR` before launching. JSON writes are atomic and no user-supplied URL is fetched.

Settings include theme, observer coordinates, auto-update flag and refresh hours (minimum two). Current desktop UI exposes theme, observer coordinates and a group selection; advanced preferences may be edited in `settings.json` while the application is closed. By default the desktop checks stations/GPS and the most recently selected group approximately every 30 minutes, but downloads each group only when the configured interval has elapsed (default 3 hours). CelesTrak enforces **at least two hours between downloads of the same GP data**; this app enforces that interval even on manual refresh. After any fetch error it preserves the cache and does not retry immediately.

## Repository structure

```text
native/app.py                 QtWebEngine desktop entry point
native/bridge.py              QWebChannel IPC, background fetch, settings/import dialogs
native/catalog.py             CelesTrak CSV, TLE validation, cache and grouping
frontend/src/main.js          UI actions, filters, rendering scheduler
frontend/src/globe.js         Three.js WebGL globe, orbit, ground track
frontend/src/propagation.js   satellite.js SGP4/SDP4, observers
frontend/src/passes.js        local rise/peak/set prediction
frontend/public/earth.jpg     bundled NASA Blue Marble texture
assets/demo.json              historical ISS + synthetic orbital demos
scripts/build.ps1             Windows onefile builder
.github/workflows/windows.yml Windows CI and automatic tagged Releases
docs/                        translations and architecture
```

## GitHub: publication, CI and releases

Create a **public GitHub repository**, upload/commit this project, then set its license to MIT (the file is already included). To publish via Git:

```powershell
git init
git add .
git commit -m "Initial OrbitWatch Desktop release"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/orbitwatch-desktop.git
git push -u origin main
```

GitHub Actions builds the Windows EXE and makes it available as an Actions artifact after each successful run. For a GitHub Release with binary attached:

```powershell
git tag v1.0.0
git push origin v1.0.0
```

The workflow's tagged `release` job attaches `OrbitWatchDesktop.exe` to **Releases**. Confirm workflows are enabled and the GitHub Actions token has permission to create releases. An EXE is not provided directly by this source ZIP unless a Windows build has actually succeeded.

## Tests, security, accuracy and limitations

```powershell
.\.venv\Scripts\python.exe -m pytest -q
cd frontend; npm run check
```

- Orbital calculations are forecasts; TLE/OMM elements become less reliable with age, drag and maneuvers. **Not for flight safety, launch collision avoidance or operational decision-making.**
- The visual display **compresses altitude** logarithmically; it is not a distance-accurate scale model. Longitude-jump drawing near the date line and sampling-based pass times are approximations.
- CelesTrak data has its **own usage rules** and is not thereby MIT-licensed. Read [CelesTrak usage policy](https://celestrak.org/usage-policy.php) and [GP formats](https://celestrak.org/NORAD/documentation/gp-data-formats.php). The application downloads only allowed CelesTrak groups and does not implement arbitrary-URL fetching.
- A single `.exe` is **not** a single native process: bundled QtWebEngine uses helper processes, included in the executable. GPU acceleration/driver support is required for the 3D visualization.
- The UI is Portuguese; the **project README is provided in five languages**, not a claim of five-language app UI.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Fork the repository, create a feature branch, add tests, and open a pull request. Examples: better dateline handling, faster bulk propagation, localization, pass interpolation, and additional optional data providers. Never commit private observer coordinates or proprietary imagery.

## License and credits

**Source code: MIT License** ([LICENSE](LICENSE)). Third-party dependencies and NASA imagery retain their own terms; see [ATTRIBUTION.md](ATTRIBUTION.md). CelesTrak is an external upstream service and is not affiliated with or endorsing this project.

**Powered by Pantheon Team @ 2026**
