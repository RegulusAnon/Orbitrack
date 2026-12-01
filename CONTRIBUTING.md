# Contributing to Orbitrack

Thank you for helping! Issues and pull requests may be written in **English, Português, Español, Français or Русский**.

> 🇧🇷 Contribuições são bem-vindas — pode escrever em português.
> 🇪🇸 Las contribuciones son bienvenidas — puede escribir en español.
> 🇫🇷 Les contributions sont les bienvenues — vous pouvez écrire en français.
> 🇷🇺 Мы рады вашему участию — можно писать по-русски.

## Ways to contribute

- **Report a bug** or **suggest a feature** with the issue templates. Include steps to reproduce, the version (Settings tab or `/api/v1/health`) and browser console / server logs.
- **Improve translations** in `frontend/src/i18n/index.tsx` and the `README.*.md` files.
- **Add data**: new CelesTrak groups in `backend/app/orbit/catalog.py` (`KNOWN_GROUPS`), operator rules (`OPERATOR_RULES`), or new data sources in `backend/app/sources/`.
- **Write code**: look for issues labelled `good first issue` or `help wanted`.

## Development setup

```bash
git clone https://github.com/RegulusAnon/orbitrack.git
cd orbitrack
make install      # Python venv + npm dependencies
make dev-api      # terminal 1 – API on :8000
make dev-web      # terminal 2 – UI on :5173
```

See the README for the version without `make`.

## Before opening a pull request

```bash
make lint   # ruff check/format + TypeScript type check
make test   # pytest + vitest
make build  # production build of the UI
```

CI runs the same checks plus a Docker build and smoke test.

## Guidelines

- **Keep it small and focused**: one topic per PR; describe the motivation and link the issue.
- **Python**: type hints, docstrings for public functions, formatted with `ruff format` (line length 110). Put orbital maths in `app/orbit/`, keep `api.py` thin.
- **TypeScript/React**: strict mode, functional components, no new global state library without discussion. Pure orbit maths belongs in `src/lib/` (no Cesium imports there, so it stays testable and worker-friendly).
- **Tests**: add or update tests for behaviour changes (`backend/tests/`, `frontend/src/lib/__tests__/`). Never call the real CelesTrak in tests — use the mock transport in `conftest.py`.
- **UI text**: every new string must be added to all five languages (missing keys fall back to English, but please translate or open an issue).
- **Data etiquette**: respect the [CelesTrak usage policy](https://celestrak.org/usage-policy.php); do not lower the 2-hour minimum refresh interval.
- **Commits**: clear, imperative messages (e.g. `Add Kuiper operator rule`). Conventional Commits are welcome but not required.
- **Licence**: by contributing you agree that your contribution is licensed under the MIT License.

## Releasing (maintainers)

1. Update `CHANGELOG.md` and the version in `backend/app/__init__.py`, `backend/pyproject.toml` and `frontend/package.json`.
2. Tag `vX.Y.Z` and push the tag: the *Publish container image* workflow pushes `ghcr.io/RegulusAnon/orbitrack`.
