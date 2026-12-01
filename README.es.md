<div align="center">

# 🛰️ Orbitrack

**Rastreador de satélites en tiempo real, de código abierto y autoalojable** — globo 3D, mapa 2D, órbitas, traza terrestre, predicción de pasos y API REST.

[![CI](https://github.com/RegulusAnon/orbitrack/actions/workflows/ci.yml/badge.svg)](https://github.com/RegulusAnon/orbitrack/actions/workflows/ci.yml)
[![Licencia: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-3776AB)
![Node](https://img.shields.io/badge/node-22-339933)
![Docker](https://img.shields.io/badge/docker-compose-2496ED)

[English](README.md) · [Português](README.pt-BR.md) · **Español** · [Français](README.fr.md) · [Русский](README.ru.md)

![Captura de pantalla de Orbitrack](docs/screenshot.png)

</div>

## Contenido

- [Funcionalidades](#funcionalidades)
- [Inicio rápido (Docker)](#inicio-rápido-docker)
- [Uso de la aplicación](#uso-de-la-aplicación)
- [Configuración](#configuración)
- [API REST](#api-rest)
- [Fuentes de datos y precisión](#fuentes-de-datos-y-precisión)
- [Desarrollo local](#desarrollo-local)
- [Arquitectura](#arquitectura)
- [Cómo contribuir](#cómo-contribuir)
- [Licencia y créditos](#licencia-y-créditos)

## Funcionalidades

- **Globo 3D y mapa 2D interactivos** (CesiumJS): cambie entre 3D, 2D y vista Columbus; sombreado día/noche.
- **Posiciones en tiempo real** de miles de satélites, propagadas con **SGP4/SDP4** en un Web Worker (satellite.js), para que la interfaz siga fluida incluso con toda la constelación Starlink.
- Para el satélite seleccionado: **órbita**, **traza terrestre** pasada y futura, **huella de cobertura**, línea de visión hasta su ubicación y cámara que lo "sigue".
- **Panel de detalles**: latitud, longitud, altitud, velocidad, iluminación/eclipse, período, apogeo, perigeo, inclinación, excentricidad, antigüedad de los elementos, operador, grupos y exportación de TLE.
- **Su ubicación** (geolocalización del navegador, clic en el globo o coordenadas manuales): acimut, elevación, distancia y **próximos pasos** (salida, culminación, puesta, duración); haga clic en un paso para ir a él.
- **Control del tiempo**: modo en vivo, pausa, avance y retroceso acelerados (hasta 1 h por segundo, en ambos sentidos), línea de tiempo desplazable e "ir a fecha".
- **Búsqueda y filtros** por nombre, NORAD ID, designador internacional, grupo/categoría y operador; las coincidencias fuera de los grupos cargados se buscan en el catálogo del servidor.
- **Actualización automática de datos** desde [CelesTrak](https://celestrak.org) (estaciones, más brillantes, GPS, Galileo, GLONASS, BeiDou, meteorología, ciencia, radioaficionados, Starlink… se puede añadir cualquier grupo), con caché local en SQLite: la aplicación sigue funcionando sin conexión.
- **Carga manual** de TLE (2 o 3 líneas), OMM JSON u OMM CSV, e **importación con un clic** de cualquier grupo de CelesTrak.
- **Números de catálogo preparados para el futuro**: los datos se manejan como CCSDS OMM, por lo que se admiten NORAD ID de 6 dígitos (asignados desde julio de 2026, que ya no caben en el formato TLE).
- **API REST** con documentación OpenAPI/Swagger: posiciones (una o varias), trazas terrestres, pasos, elementos orbitales, búsqueda.
- **Interfaz adaptable**, tema claro/oscuro e interfaz en **5 idiomas** (English, Português, Español, Français, Русский).
- **Catálogo de demostración precargado** (~57 satélites conocidos) para ver algo desde el primer arranque, incluso sin Internet.
- Un contenedor, un comando: `docker compose up`.

## Inicio rápido (Docker)

Requisitos: [Docker](https://docs.docker.com/get-docker/) con el plugin Compose.

```bash
git clone https://github.com/RegulusAnon/orbitrack.git
cd orbitrack
docker compose up -d
```

Abra **http://localhost:8080**. La documentación de la API está en **http://localhost:8080/docs**.

En el primer arranque el catálogo de demostración aparece de inmediato; en aproximadamente un minuto el servidor descarga los elementos actuales de CelesTrak y lo reemplaza. Los datos se guardan en el volumen Docker `orbitrack-data`.

Configuración opcional:

```bash
cp .env.example .env   # edite y luego:
docker compose up -d   # recrea el contenedor con la nueva configuración
```

Comandos útiles: `docker compose logs -f`, `git pull && docker compose up -d --build` (actualizar), `docker compose down` (detener).

Sin Compose:

```bash
docker build -t orbitrack .
docker run -d -p 8080:8000 -v orbitrack-data:/data --name orbitrack orbitrack
```

## Uso de la aplicación

| Dónde | Qué puede hacer |
| --- | --- |
| Pestaña **Satélites** | Buscar por nombre / NORAD ID / operador, activar y desactivar grupos, filtrar por operador, hacer clic en un satélite para seleccionarlo. |
| Pestaña **Ubicación** | Usar la ubicación del dispositivo, elegir un punto en el globo o escribir coordenadas. Se guarda solo en su navegador. |
| Pestaña **Datos** | Importar un grupo de CelesTrak (p. ej. `oneweb`, `geo`, `iridium-NEXT`), subir texto o archivos TLE/OMM, actualizar o eliminar grupos. |
| Pestaña **Ajustes** | Idioma, tema, nombres de satélites, sombreado día/noche, capas de órbita / traza terrestre / cobertura. |
| Barra superior | Botón **En vivo**, hora de la simulación (clic para ir a una fecha), pausa y aceleración del tiempo (◀ = hacia atrás). |
| Parte inferior | Reloj y línea de tiempo de Cesium: arrastre para moverse en el tiempo; botones de vista inicial y modos 3D/2D/Columbus. |
| Panel de detalles | Estado en vivo, ángulos de observación desde su ubicación, parámetros orbitales, próximos pasos (clic para ir a uno), *Seguir* y *Copiar TLE*. |

Colores de los puntos: **LEO** (cian), **MEO** (amarillo), **GEO** (naranja), **HEO** (rosa). El satélite seleccionado se puede compartir mediante la URL (`?sat=25544`).

### Ejemplo: seguir la ISS y saber cuándo pasa sobre usted

1. Abra la pestaña **Ubicación** y haga clic en *Usar mi ubicación* (o escriba, por ejemplo, `40.42`, `-3.70`).
2. En la pestaña **Satélites**, busque `ISS` y haga clic en ella.
3. El panel de detalles muestra los próximos pasos; haga clic en uno y use **10×** para verla cruzar su cielo.

### Ejemplo: subir sus propios elementos orbitales

Pegue esto en **Datos → Subir TLE / OMM** (nombre del grupo `mis-sats`):

```
ISS (ZARYA)
1 25544U 98067A   19343.69339541  .00001764  00000-0  38792-4 0  9991
2 25544  51.6439 211.2001 0007417  17.6667  85.6398 15.50103472202482
```

Hay más ejemplos en [`examples/`](examples).

## Configuración

Toda la configuración se hace con variables de entorno (o entradas en `.env`). Consulte [`.env.example`](.env.example) para la lista completa y comentada.

| Variable | Valor por defecto | Descripción |
| --- | --- | --- |
| `ORBITRACK_PORT` | `8080` | Puerto del host publicado por Docker Compose. |
| `CELESTRAK_GROUPS` | `stations,visual,gps-ops,galileo,glo-ops,beidou,weather,science,amateur,starlink` | Grupos de CelesTrak descargados y mantenidos al día. |
| `TLE_REFRESH_HOURS` | `12` | Intervalo de actualización (mínimo 2 h, según la política de uso de CelesTrak). |
| `FETCH_ON_STARTUP` | `true` | Descargar los grupos desactualizados al iniciar el servidor. |
| `DEFAULT_GROUPS` | `stations,visual` | Grupos mostrados en el globo en la primera visita de un usuario. |
| `PRELOAD_DEMO` | `true` | Cargar el catálogo de demostración cuando la caché esté vacía. |
| `ADMIN_TOKEN` | *(vacío)* | Si se define, subir/importar/actualizar/eliminar requieren `Authorization: Bearer <token>`. **Defínalo en servidores públicos.** |
| `IMAGERY_PROVIDER` | `naturalearth` | Mapa base: `naturalearth` (incluido, sin conexión), `osm`, `custom` o `ion`. |
| `IMAGERY_URL` / `IMAGERY_CREDIT` | *(vacío)* | Plantilla de URL de teselas XYZ y atribución para `custom`. |
| `CESIUM_ION_TOKEN` | *(vacío)* | Solo para `IMAGERY_PROVIDER=ion` (imágenes Bing vía Cesium ion). |
| `SATCAT_ENRICH` | `false` | Añadir propietario/tipo/fecha de lanzamiento desde el SATCAT CSV de CelesTrak. |
| `CORS_ORIGINS` | `*` | Orígenes permitidos para la API. |
| `DATA_DIR` | `/data` (Docker) | Ubicación de la caché SQLite. |
| `LOG_LEVEL` | `INFO` | Nivel de registro de Python. |

> **Sobre `osm`:** los servidores públicos de teselas de OpenStreetMap tienen una [política de uso](https://operations.osmfoundation.org/policies/tiles/) que prohíbe el uso intensivo. En instalaciones con mucho tráfico, use su propio servidor de teselas con `custom`.

## API REST

Ruta base: `/api/v1`. Documentación interactiva: `/docs` (Swagger UI) y `/redoc`. Las horas están en ISO 8601 (UTC si no se indica zona).

| Método y ruta | Descripción |
| --- | --- |
| `GET /health` | Estado, versión, número de satélites. |
| `GET /satellites?q=&group=&operator=&limit=&offset=` | Buscar en el catálogo. |
| `GET /satellites/elements?group=&ids=` | Elementos OMM completos (para propagación en el cliente). |
| `GET /satellites/{norad_id}` | Metadatos, elementos, parámetros orbitales derivados, TLE. |
| `GET /satellites/{norad_id}/tle` | Elementos como texto TLE de 3 líneas. |
| `GET /satellites/{norad_id}/position?time=&lat=&lon=&alt_m=` | Posición/velocidad (geodésica, ECEF, ECI) y ángulos de observación. |
| `GET /positions?ids=25544,20580&group=&time=` | Posiciones de varios satélites a la vez. |
| `GET /satellites/{norad_id}/track?start=&minutes=&step=` | Traza terrestre. |
| `GET /satellites/{norad_id}/passes?lat=&lon=&alt_m=&days=&min_elevation=` | Predicción de pasos. |
| `GET /groups`, `GET /groups/catalog`, `GET /operators` | Grupos en caché, grupos importables de CelesTrak, operadores. |
| `POST /groups/import` `{"group": "oneweb"}` | Importar un grupo de CelesTrak 🔒 |
| `POST /groups/{id}/refresh`, `DELETE /groups/{id}` | Actualizar / eliminar un grupo 🔒 |
| `POST /elements` (multipart: `text` o `file`, `group`) | Subir TLE / OMM JSON / OMM CSV 🔒 |

🔒 = requiere `ADMIN_TOKEN` cuando está configurado.

```bash
# ¿Dónde está la ISS ahora y está sobre el horizonte en Madrid?
curl "http://localhost:8080/api/v1/satellites/25544/position?lat=40.42&lon=-3.70"

# Próximos pasos de la ISS por encima de 20° sobre Ciudad de México en 3 días
curl "http://localhost:8080/api/v1/satellites/25544/passes?lat=19.43&lon=-99.13&days=3&min_elevation=20"

# Posiciones de todos los satélites GPS en un instante dado
curl "http://localhost:8080/api/v1/positions?group=gps-ops&time=2026-12-24T18:00:00Z"

# Subir un archivo TLE al grupo "mis-sats"
curl -F group=mis-sats -F file=@examples/sample-tle.txt http://localhost:8080/api/v1/elements
```

Hay clientes en Python y JavaScript en [`examples/`](examples); más detalles en [`docs/API.md`](docs/API.md).

## Fuentes de datos y precisión

- Los **elementos orbitales** provienen de [CelesTrak](https://celestrak.org/NORAD/elements/) (datos GP públicos de la Fuerza Espacial de EE. UU.), descargados en formato OMM JSON. Respete la [política de uso de CelesTrak](https://celestrak.org/usage-policy.php): Orbitrack nunca descarga el mismo grupo más de una vez cada 2 horas.
- La **propagación** usa SGP4/SDP4: [satellite.js](https://github.com/shashwatak/satellite-js) en el navegador, [python-sgp4](https://github.com/brandon-rhodes/python-sgp4) + [Skyfield](https://rhodesmill.org/skyfield/) en el servidor (pasos, API). La precisión de SGP4 suele ser del orden de un kilómetro cerca de la época de los elementos y empeora unos pocos km por día; es ideal para visualización y planificación de pasos, **no** para evitar colisiones ni para apuntamiento de precisión.
- El **catálogo de demostración** es sintético: las órbitas son representativas de cada satélite real (altitud, inclinación), pero las posiciones *no* son reales. Aparece como "demo" en la interfaz y se reemplaza automáticamente por datos reales. Regenérelo con `make demo-catalog`.

## Desarrollo local

Requisitos: Python 3.11+, Node.js 22+.

```bash
make install    # crea .venv e instala las dependencias del backend y del frontend
make dev-api    # FastAPI en http://localhost:8000 (recarga automática)
make dev-web    # Vite en http://localhost:5173 (redirige /api a :8000)
make test       # pytest + vitest
make lint       # ruff + comprobación de tipos TypeScript
```

Sin `make`:

```bash
python3 -m venv .venv && .venv/bin/pip install -r backend/requirements-dev.txt
cd backend && ../.venv/bin/uvicorn app.main:app --reload        # terminal 1
cd frontend && npm ci && npm run dev                             # terminal 2
```

Para servir la interfaz compilada desde la API (como hace el contenedor): ejecute `npm run build` en `frontend/` e inicie la API con `STATIC_DIR=../frontend/dist`.

## Arquitectura

```
┌─────────── Navegador ───────────┐        ┌─────────── Servidor (un contenedor) ───────────┐
│ UI React ── globo CesiumJS       │  HTTP  │ FastAPI  /api/v1  (+ sirve la UI compilada)     │
│    │                             │ ◀────▶ │   ├─ Skyfield/SGP4: posiciones, trazas, pasos   │
│    └─ Web Worker: satellite.js   │        │   ├─ Caché SQLite (grupos, elementos OMM)       │
│       SGP4 para cada satélite    │        │   └─ Actualizador ── CelesTrak (cada N horas)   │
└──────────────────────────────────┘        └─────────────────────────────────────────────────┘
```

```
backend/            aplicación FastAPI (Python)
  app/api.py          rutas REST
  app/orbit/          análisis de elementos (TLE/OMM), propagación SGP4, pasos, catálogo de grupos/operadores
  app/sources/        cliente de CelesTrak
  app/store.py        repositorio SQLite
  app/updater.py      actualización periódica + catálogo de demostración
  tests/              pruebas pytest
frontend/           React + TypeScript + Vite
  src/globe/          vista CesiumJS
  src/lib/            matemática orbital, propagación en worker, formato
  src/components/     paneles (satélites, detalles, ubicación, datos, ajustes, barra de tiempo)
  src/i18n/           traducciones (en, pt, es, fr, ru)
scripts/            generador del catálogo de demostración
examples/           archivos TLE/OMM de ejemplo y clientes de la API
docs/               referencia de la API, notas de arquitectura, captura de pantalla
```

Lea [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) para conocer las decisiones de diseño y los puntos de extensión (nuevas fuentes de datos, grupos, operadores, idiomas).

## Cómo contribuir

Las contribuciones son bienvenidas: informes de errores, funcionalidades, traducciones y documentación. Lea [CONTRIBUTING.md](CONTRIBUTING.md) y el [Código de Conducta](CODE_OF_CONDUCT.md). Problemas de seguridad: consulte [SECURITY.md](SECURITY.md). Puede escribir issues y PR en español.

## Licencia y créditos

Orbitrack se distribuye bajo la [Licencia MIT](LICENSE).

Se apoya en excelentes proyectos de código abierto: [CesiumJS](https://cesium.com/platform/cesiumjs/) (Apache-2.0), [satellite.js](https://github.com/shashwatak/satellite-js) (MIT), [Skyfield](https://rhodesmill.org/skyfield/) y [python-sgp4](https://github.com/brandon-rhodes/python-sgp4) (MIT), [FastAPI](https://fastapi.tiangolo.com/) (MIT), [React](https://react.dev/) (MIT) y [Vite](https://vite.dev/) (MIT). Mapa base: Natural Earth II (dominio público). Datos orbitales: [CelesTrak](https://celestrak.org), del Dr. T.S. Kelso.
