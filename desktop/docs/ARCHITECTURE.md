# Technical architecture

**Powered by Pantheon Team @ 2026**

`QtWebEngine QMainWindow` loads local `ui-dist/index.html` and uses `QWebChannel` to expose the **five explicitly allowlisted** native methods `bootstrap`, `saveSettings`, `importTle`, `importFile`, and `updateGroup` (plus native `nativeEvent` signal). No HTTP service, no credentials, no public server.

`Catalog` manages per-group OMM rows, user TLE imports and timestamp metadata, storing JSON atomically. Its HTTP client uses fixed `https://celestrak.org/NORAD/elements/gp.php` plus allowlisted group names and `FORMAT=CSV` and throttles each request to ≥2 hours, including failed attempts. The UI updates on a Qt worker thread completion signal. Failed upstream responses do not destroy cached elements.

`satellite.js` 6.0.2 initializes records through `json2satrec` for OMM or `twoline2satrec` for legacy user-supplied TLE. Positions are propagated against the selected simulation time (UTC). `eciToGeodetic`, `eciToEcf` and WGS84 look angles support rendering and observer-relative geometry; 3D is rendered with Three.js. ECI velocity is the Euclidean norm of the SGP4 velocity vector. Mean period is `1440/MEAN_MOTION` (minutes); actual osculating period differs.

The orbital path renders samples in the Earth-fixed frame, around the current time. The ground track is similarly sampled at Earth's surface, and can have a visible discontinuity near the international date line. The renderer uses a logarithmic visual altitude offset, not realistic orbital radius-to-scale. `passes.js` finds **complete above-10° elevation windows** in the next 48h by local sampled look-angle calculations and linear crossing interpolation. Predictions can be off by approximately one sample interval; complex/noisy passes deserve finer numerical refinement.

Local data is stored using Qt `QStandardPaths.AppDataLocation` or `ORBITWATCH_DATA_DIR`; packaged demo assets are read-only. Only the current user has access to the app's local settings by default, subject to OS permissions.

## Local file compatibility

Vite is configured to emit a **classic IIFE JavaScript bundle** (`ui-dist/assets/orbitwatch.js`) and a standalone stylesheet (`ui-dist/orbitwatch.css`), rather than a `type="module"` entrypoint. A Vite plugin copies the HTML template with a classic script tag. This avoids Chromium's restrictions on ES module loading from `file://` pages without opening a local server or adding insecure WebEngine command-line flags. `frontend/public/earth.jpg` is copied into `ui-dist/`.
