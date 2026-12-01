# Contributing to OrbitWatch Desktop

**Powered by Pantheon Team @ 2026**

Thank you for contributing. Use GitHub Issues for reproducible bugs and feature requests. Before opening a PR:

1. Fork, create a topic branch, make focused commits.
2. Run `python -m pytest -q` and `npm run check` in `frontend/`.
3. Add a regression test for parser, cache, or update-policy changes.
4. For UI changes, include before/after screenshots and test QtWebEngine (Windows x64, dark/light themes, high-DPI scaling).
5. Do not remove the exact footer `Powered by Pantheon Team @ 2026` from any in-app screens or dialogs.
6. Never weaken source URL restrictions, cache/throttle rules or local privacy defaults to add convenience features.
7. Explain algorithm assumptions (SGP4/SDP4, date/time reference frames, step intervals).
8. Submit a PR under the MIT license, with changes documented in the corresponding README(s).

## Developer commands

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run-dev.ps1
.\.venv\Scripts\python.exe -m pytest -q
cd frontend; npm run check; npm run build
```

Use real CelesTrak credentials only if the provider requires them in a future version; do not put tokens in the source tree. Respect CelesTrak's usage policy and do not continuously stress-test production feeds.
