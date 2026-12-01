# OrbitWatch Desktop — Windows Satellite Orbit Tracker

**Languages:** [Português](../README.md) · English · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md)

**Powered by Pantheon Team @ 2026** · MIT open-source source code

OrbitWatch Desktop is a self-contained, offline-first Windows x64 desktop application with an interactive 3D Earth. It uses **satellite.js** (SGP4/SDP4) to predict satellite positions from CelesTrak OMM/CSV records or imported TLEs. It is a **prediction**, not live spacecraft telemetry or a safety-critical navigation tool.

## Features

- WebGL 3D globe, multiple satellite markers, the selected satellite's orbit and ground track; intuitive mouse/trackpad controls.
- Search by name/NORAD, constellation/group, and inferred (not verified) operator.
- Detailed WGS84 geographic location/altitude, inertial speed, inclination, approximate orbital period and source-element age.
- Observer latitude/longitude for next 48-hour passes above 10° elevation and current azimuth/elevation/range.
- Real-time mode and ±24-hour time travel, light/dark theme, local cache and optional updates.
- Data updates from official CelesTrak GP/OMM **CSV** (including six-digit+ IDs); legacy 2LE/3LE imports with checksum checks; example stations, GPS, Starlink, Galileo and other allowlisted groups.
- Bundled historical ISS element set and **synthetic example** orbits. Synthetic or historical data must not be treated as live satellite tracking.
- Mandatory visible credit in the main window and import dialog: **Powered by Pantheon Team @ 2026**.

## Run the Windows executable

Windows 10/11 **x64** with functioning WebGL graphics. After a successful GitHub release build, download `OrbitWatchDesktop.exe` from the repository's **Releases** page and run it; an installer is not needed. The app embeds Python, QtWebEngine, the JavaScript bundle and Earth image. Internet is optional after installation, but **fresh elements need Internet**. PyInstaller's one-file output extracts runtime files into a temporary directory on startup. Binary size and first-start delay can be significant because QtWebEngine includes Chromium. A locally built unsigned EXE may trigger SmartScreen.

## Build the `.exe` yourself

On **Windows x64**, install Python **3.12 x64** with pip/venv, Node.js **22** and npm, and PowerShell. From the project root:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build.ps1
```

This installs frontend/backend dependencies, checks JS, runs Python tests and creates `dist\OrbitWatchDesktop.exe`. Or manually:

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

Windows executables must be compiled on Windows. For development after building the UI, run `.\.venv\Scripts\python.exe -m native.app`.

## Usage examples

Launch, choose CelesTrak **Stations** or **GPS operational**, and press Update. Select a satellite from the left list or globe to inspect orbit and ground track. Enter coordinates and Apply location to calculate passes. Examples: Rio de Janeiro `-22.9068, -43.1729`, Madrid `40.4168, -3.7038`. Slide the clock to simulate the orbit ±24 hours. To use a local element set, open **Import TLE**, paste a checksum-valid 2LE/3LE block or choose `.tle`/`.txt`. Importing a matching NORAD ID overrides that object only in your local catalog.

## Cache, updates and settings

`catalog.json` and `settings.json` are stored in the user-specific Qt AppData directory, typically under `%APPDATA%\Pantheon Team\OrbitWatch Desktop\`, or in `ORBITWATCH_DATA_DIR` if that environment variable is set. A stale-but-valid cache remains usable offline. Default CelesTrak updates check stations/GPS and the most recently selected group. Requests for the same GP group are **never made more often than every two hours**, even after a failure or manual refresh (default configured interval: 3h). The service's [usage policy](https://celestrak.org/usage-policy.php) applies and upstream data is not part of the MIT software license. Observer coordinates are not sent to CelesTrak. Advanced options (auto-update, interval) can be edited in settings.json while the app is closed.

## GitHub repository, Windows CI and Releases

Publish this directory in a public repository; commit the MIT `LICENSE` and the GitHub Actions workflow. The workflow tests and builds a Windows one-file executable as an artifact after each commit. Pushing a version tag triggers a GitHub Release with the executable attached:

```powershell
git init
git add .
git commit -m "Initial OrbitWatch Desktop"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/orbitwatch-desktop.git
git push -u origin main
git tag v1.0.0
git push origin v1.0.0
```

The provided source ZIP itself does **not** include a compiled EXE. Check Windows CI results before distributing a binary and consider code signing.

## Contributing, testing and security

Read [CONTRIBUTING.md](../CONTRIBUTING.md), [SECURITY.md](../SECURITY.md) and [ARCHITECTURE.md](ARCHITECTURE.md). Run `python -m pytest -q` and `npm run check` from the frontend directory. Send focused GitHub pull requests with tests and documentation. The app does not host a local HTTP API or contact arbitrary external URLs. Satellite orbital estimates can become inaccurate with stale elements, maneuvers or drag. The displayed altitude is visually compressed. Pass predictions are sampling-based approximations.

## Licensing and acknowledgments

MIT source code. Qt/PySide6 is distributed under separate LGPL/GPL/commercial license options; all third-party software and imagery retain their licenses. See [ATTRIBUTION.md](../ATTRIBUTION.md). NASA Blue Marble provides the Earth texture; CelesTrak provides upstream orbital elements. Neither organization endorses this project.

**Powered by Pantheon Team @ 2026**
