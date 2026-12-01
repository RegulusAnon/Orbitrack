# Security and disclosure

**Powered by Pantheon Team @ 2026**

This app makes HTTPS requests only to a fixed CelesTrak endpoint, with allowlisted group names. The local UI uses QWebChannel and does not listen on a TCP port. TLE imports validate checksums and size; CSV responses have a 10 MB cap. Download failures retain existing cache. Observer coordinates stay in local AppData settings.

For vulnerabilities, do not open a public issue with exploit details. Use GitHub private vulnerability reporting if enabled on the repository; otherwise contact the repository maintainers privately using the contact methods listed in that repository. Do not report fake satellite results as a confirmed security breach without a reproducible test.

For release builds, pin and review dependencies, run `pip audit` or equivalent and `npm audit`, scan and sign produced executables, and verify GitHub Actions results. This educational application must not be used for safety-critical flight operations.
