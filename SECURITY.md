# Security policy

## Supported versions

Security fixes are applied to the latest release on the `main` branch.

## Reporting a vulnerability

Please **do not open a public issue**. Use GitHub's private vulnerability reporting:
https://github.com/RegulusAnon/orbitrack/security/advisories/new

Include a description, steps to reproduce and the affected version. You should receive an answer within a few days.

## Hardening a public deployment

- Set `ADMIN_TOKEN` so that only you can upload data, import or delete groups.
- Put Orbitrack behind a reverse proxy with HTTPS (Caddy, Traefik, nginx…).
- Restrict `CORS_ORIGINS` to the origins that need API access.
- Keep the image up to date (`git pull && docker compose up -d --build`).
