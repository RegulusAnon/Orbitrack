# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/) and the project uses [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-01

### Added
- CesiumJS 3D globe / 2D map with real-time SGP4/SDP4 propagation in a Web Worker.
- Orbit, ground track, coverage footprint, line of sight and follow camera for the selected satellite.
- Details panel with live state, look angles, orbit parameters, sunlight/eclipse and TLE export.
- Observer location (geolocation, globe pick, manual), pass predictions with jump-to-pass.
- Time controls: live, pause, time warp forwards and backwards, timeline, go to date.
- Search and filters by name, NORAD ID, designator, group and operator.
- FastAPI backend with SQLite cache, automatic CelesTrak refresh (OMM JSON, 6-digit catalog numbers), TLE/OMM upload and group import.
- REST API: positions, multi-satellite positions, ground tracks, passes, elements, search; optional admin token.
- Light/dark themes and UI in English, Portuguese, Spanish, French and Russian.
- Bundled synthetic demo catalog for offline first start.
- Dockerfile, docker-compose, CI (tests, type check, Docker smoke test) and container publishing workflow.
- READMEs in five languages.
