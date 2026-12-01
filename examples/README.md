# Examples

| File | What it is |
| --- | --- |
| `sample-tle.txt` | 3-line TLEs. The ISS set is a real historical element set (epoch 2019-12-09); the others are the synthetic demo orbits, exported as TLE. |
| `sample-omm.json` | OMM JSON (CelesTrak `FORMAT=JSON` layout). |
| `sample-omm.csv` | OMM CSV with header (CelesTrak `FORMAT=CSV` layout). |
| `api_client.py` | Python client: current position, look angles and passes (standard library only). |
| `api_client.mjs` | Node.js 18+/browser client: positions of a whole group. |
| `curl.sh` | A tour of the REST API with `curl`. |

Upload any sample through the web UI (**Data → Upload TLE / OMM**) or with:

```bash
curl -F group=samples -F file=@sample-tle.txt http://localhost:8080/api/v1/elements
```

All scripts read the server URL from `ORBITRACK_URL` (default `http://localhost:8080`).

> Real, current element sets come from CelesTrak, e.g.
> `https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=TLE`
