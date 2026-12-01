<div align="center">

# 🛰️ Orbitrack

**Suivi de satellites en temps réel, open source et auto-hébergeable** — globe 3D, carte 2D, orbites, traces au sol, prédiction des passages et API REST.

[![CI](https://github.com/RegulusAnon/orbitrack/actions/workflows/ci.yml/badge.svg)](https://github.com/RegulusAnon/orbitrack/actions/workflows/ci.yml)
[![Licence : MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-3776AB)
![Node](https://img.shields.io/badge/node-22-339933)
![Docker](https://img.shields.io/badge/docker-compose-2496ED)

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md) · **Français** · [Русский](README.ru.md)

![Capture d'écran d'Orbitrack](docs/screenshot.png)

</div>

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Démarrage rapide (Docker)](#démarrage-rapide-docker)
- [Utiliser l'application](#utiliser-lapplication)
- [Configuration](#configuration)
- [API REST](#api-rest)
- [Sources de données et précision](#sources-de-données-et-précision)
- [Développement local](#développement-local)
- [Architecture](#architecture)
- [Contribuer](#contribuer)
- [Licence et remerciements](#licence-et-remerciements)

## Fonctionnalités

- **Globe 3D et carte 2D interactifs** (CesiumJS) : basculez entre 3D, 2D et vue Columbus ; ombrage jour/nuit.
- **Positions en temps réel** de milliers de satellites, propagées avec **SGP4/SDP4** dans un Web Worker (satellite.js) pour que l'interface reste fluide, même avec toute la constellation Starlink.
- Pour le satellite sélectionné : **orbite**, **trace au sol** passée et future, **empreinte de couverture**, ligne de visée vers votre position et caméra qui le « suit ».
- **Panneau de détails** : latitude, longitude, altitude, vitesse, éclairement/éclipse, période, apogée, périgée, inclinaison, excentricité, âge des éléments, opérateur, groupes et export TLE.
- **Votre position** (géolocalisation du navigateur, clic sur le globe ou coordonnées saisies) : azimut, élévation, distance et **prochains passages** (lever, culmination, coucher, durée) ; cliquez sur un passage pour vous y rendre.
- **Contrôle du temps** : mode direct, pause, avance et retour accélérés (jusqu'à 1 h par seconde, dans les deux sens), frise chronologique déplaçable et « aller à la date ».
- **Recherche et filtres** par nom, NORAD ID, désignation internationale, groupe/catégorie et opérateur ; les résultats hors des groupes chargés sont recherchés dans le catalogue du serveur.
- **Mise à jour automatique des données** depuis [CelesTrak](https://celestrak.org) (stations, plus brillants, GPS, Galileo, GLONASS, BeiDou, météo, science, radioamateur, Starlink… n'importe quel groupe peut être ajouté), avec cache local SQLite : l'application continue de fonctionner hors ligne.
- **Import manuel** de TLE (2 ou 3 lignes), OMM JSON ou OMM CSV, et **import en un clic** de n'importe quel groupe CelesTrak.
- **Numéros de catalogue pérennes** : les données sont traitées au format CCSDS OMM, donc les NORAD ID à 6 chiffres (attribués depuis juillet 2026, qui ne tiennent plus dans le format TLE) sont pris en charge.
- **API REST** documentée avec OpenAPI/Swagger : positions (une ou plusieurs), traces au sol, passages, éléments orbitaux, recherche.
- **Interface adaptative**, thème clair/sombre et interface en **5 langues** (English, Português, Español, Français, Русский).
- **Catalogue de démonstration préchargé** (~57 satellites connus) pour voir quelque chose dès le premier lancement, même sans Internet.
- Un conteneur, une commande : `docker compose up`.

## Démarrage rapide (Docker)

Prérequis : [Docker](https://docs.docker.com/get-docker/) avec le plugin Compose.

```bash
git clone https://github.com/RegulusAnon/orbitrack.git
cd orbitrack
docker compose up -d
```

Ouvrez **http://localhost:8080**. La documentation de l'API se trouve sur **http://localhost:8080/docs**.

Au premier lancement, le catalogue de démonstration s'affiche immédiatement ; en une minute environ, le serveur télécharge les éléments actuels depuis CelesTrak et le remplace. Les données sont conservées dans le volume Docker `orbitrack-data`.

Configuration facultative :

```bash
cp .env.example .env   # modifiez, puis :
docker compose up -d   # recrée le conteneur avec les nouveaux réglages
```

Commandes utiles : `docker compose logs -f`, `git pull && docker compose up -d --build` (mise à jour), `docker compose down` (arrêt).

Sans Compose :

```bash
docker build -t orbitrack .
docker run -d -p 8080:8000 -v orbitrack-data:/data --name orbitrack orbitrack
```

## Utiliser l'application

| Où | Ce que vous pouvez faire |
| --- | --- |
| Onglet **Satellites** | Rechercher par nom / NORAD ID / opérateur, activer ou désactiver des groupes, filtrer par opérateur, cliquer sur un satellite pour le sélectionner. |
| Onglet **Position** | Utiliser la position de l'appareil, choisir un point sur le globe ou saisir des coordonnées. Stockée uniquement dans votre navigateur. |
| Onglet **Données** | Importer un groupe CelesTrak (ex. `oneweb`, `geo`, `iridium-NEXT`), envoyer du texte ou des fichiers TLE/OMM, actualiser ou supprimer des groupes. |
| Onglet **Réglages** | Langue, thème, noms des satellites, ombrage jour/nuit, affichage de l'orbite / de la trace au sol / de l'empreinte. |
| Barre du haut | Bouton **En direct**, heure de la simulation (cliquez pour aller à une date), pause et accélération du temps (◀ = en arrière). |
| En bas | Horloge et frise chronologique de Cesium : faites glisser pour naviguer dans le temps ; boutons vue initiale et modes 3D/2D/Columbus. |
| Panneau de détails | État en direct, angles de visée depuis votre position, paramètres orbitaux, prochains passages (cliquez pour y aller), *Suivre* et *Copier le TLE*. |

Couleurs des points : **LEO** (cyan), **MEO** (jaune), **GEO** (orange), **HEO** (rose). Le satellite sélectionné peut être partagé via l'URL (`?sat=25544`).

### Exemple : suivre l'ISS et savoir quand elle passe au-dessus de vous

1. Ouvrez l'onglet **Position** et cliquez sur *Utiliser ma position* (ou saisissez par exemple `48.85`, `2.35`).
2. Dans l'onglet **Satellites**, recherchez `ISS` et cliquez dessus.
3. Le panneau de détails liste les prochains passages ; cliquez sur l'un d'eux puis sur **10×** pour la voir traverser votre ciel.

### Exemple : envoyer vos propres éléments orbitaux

Collez ceci dans **Données → Envoyer des TLE / OMM** (nom de groupe `mes-sats`) :

```
ISS (ZARYA)
1 25544U 98067A   19343.69339541  .00001764  00000-0  38792-4 0  9991
2 25544  51.6439 211.2001 0007417  17.6667  85.6398 15.50103472202482
```

D'autres exemples se trouvent dans [`examples/`](examples).

## Configuration

Tous les réglages sont des variables d'environnement (ou des entrées du fichier `.env`). Voir [`.env.example`](.env.example) pour la liste complète et commentée.

| Variable | Défaut | Description |
| --- | --- | --- |
| `ORBITRACK_PORT` | `8080` | Port de l'hôte publié par Docker Compose. |
| `CELESTRAK_GROUPS` | `stations,visual,gps-ops,galileo,glo-ops,beidou,weather,science,amateur,starlink` | Groupes CelesTrak téléchargés et tenus à jour. |
| `TLE_REFRESH_HOURS` | `12` | Intervalle de mise à jour (2 h minimum, selon la politique d'utilisation de CelesTrak). |
| `FETCH_ON_STARTUP` | `true` | Télécharger les groupes périmés au démarrage du serveur. |
| `DEFAULT_GROUPS` | `stations,visual` | Groupes affichés sur le globe lors de la première visite d'un utilisateur. |
| `PRELOAD_DEMO` | `true` | Charger le catalogue de démonstration quand le cache est vide. |
| `ADMIN_TOKEN` | *(vide)* | Si défini, l'envoi/import/actualisation/suppression exigent `Authorization: Bearer <token>`. **À définir sur un serveur public.** |
| `IMAGERY_PROVIDER` | `naturalearth` | Fond de carte : `naturalearth` (inclus, hors ligne), `osm`, `custom` ou `ion`. |
| `IMAGERY_URL` / `IMAGERY_CREDIT` | *(vide)* | Modèle d'URL de tuiles XYZ et attribution pour `custom`. |
| `CESIUM_ION_TOKEN` | *(vide)* | Uniquement pour `IMAGERY_PROVIDER=ion` (imagerie Bing via Cesium ion). |
| `SATCAT_ENRICH` | `false` | Ajouter propriétaire/type/date de lancement depuis le SATCAT CSV de CelesTrak. |
| `CORS_ORIGINS` | `*` | Origines autorisées pour l'API. |
| `DATA_DIR` | `/data` (Docker) | Emplacement du cache SQLite. |
| `LOG_LEVEL` | `INFO` | Niveau de journalisation Python. |

> **À propos de `osm` :** les serveurs de tuiles publics d'OpenStreetMap ont une [politique d'utilisation](https://operations.osmfoundation.org/policies/tiles/) qui interdit un usage intensif. Pour une installation très fréquentée, utilisez votre propre serveur de tuiles avec `custom`.

## API REST

Chemin de base : `/api/v1`. Documentation interactive : `/docs` (Swagger UI) et `/redoc`. Les heures sont au format ISO 8601 (UTC si aucun fuseau n'est indiqué).

| Méthode et chemin | Description |
| --- | --- |
| `GET /health` | État, version, nombre de satellites. |
| `GET /satellites?q=&group=&operator=&limit=&offset=` | Rechercher dans le catalogue. |
| `GET /satellites/elements?group=&ids=` | Éléments OMM complets (pour la propagation côté client). |
| `GET /satellites/{norad_id}` | Métadonnées, éléments, paramètres orbitaux dérivés, TLE. |
| `GET /satellites/{norad_id}/tle` | Éléments au format texte TLE à 3 lignes. |
| `GET /satellites/{norad_id}/position?time=&lat=&lon=&alt_m=` | Position/vitesse (géodésique, ECEF, ECI) et angles de visée. |
| `GET /positions?ids=25544,20580&group=&time=` | Positions de plusieurs satellites à la fois. |
| `GET /satellites/{norad_id}/track?start=&minutes=&step=` | Trace au sol. |
| `GET /satellites/{norad_id}/passes?lat=&lon=&alt_m=&days=&min_elevation=` | Prédiction des passages. |
| `GET /groups`, `GET /groups/catalog`, `GET /operators` | Groupes en cache, groupes CelesTrak importables, opérateurs. |
| `POST /groups/import` `{"group": "oneweb"}` | Importer un groupe CelesTrak 🔒 |
| `POST /groups/{id}/refresh`, `DELETE /groups/{id}` | Actualiser / supprimer un groupe 🔒 |
| `POST /elements` (multipart : `text` ou `file`, `group`) | Envoyer TLE / OMM JSON / OMM CSV 🔒 |

🔒 = nécessite `ADMIN_TOKEN` lorsqu'il est configuré.

```bash
# Où est l'ISS maintenant, et est-elle au-dessus de l'horizon à Paris ?
curl "http://localhost:8080/api/v1/satellites/25544/position?lat=48.85&lon=2.35"

# Prochains passages de l'ISS au-dessus de 20° sur Montréal dans les 3 jours
curl "http://localhost:8080/api/v1/satellites/25544/passes?lat=45.50&lon=-73.57&days=3&min_elevation=20"

# Positions de tous les satellites GPS à un instant donné
curl "http://localhost:8080/api/v1/positions?group=gps-ops&time=2026-12-24T18:00:00Z"

# Envoyer un fichier TLE dans le groupe « mes-sats »
curl -F group=mes-sats -F file=@examples/sample-tle.txt http://localhost:8080/api/v1/elements
```

Des clients Python et JavaScript se trouvent dans [`examples/`](examples) ; plus de détails dans [`docs/API.md`](docs/API.md).

## Sources de données et précision

- Les **éléments orbitaux** proviennent de [CelesTrak](https://celestrak.org/NORAD/elements/) (données GP publiques de l'US Space Force), téléchargés au format OMM JSON. Merci de respecter la [politique d'utilisation de CelesTrak](https://celestrak.org/usage-policy.php) : Orbitrack ne télécharge jamais le même groupe plus d'une fois toutes les 2 heures.
- La **propagation** utilise SGP4/SDP4 : [satellite.js](https://github.com/shashwatak/satellite-js) dans le navigateur, [python-sgp4](https://github.com/brandon-rhodes/python-sgp4) + [Skyfield](https://rhodesmill.org/skyfield/) sur le serveur (passages, API). La précision de SGP4 est typiquement de l'ordre du kilomètre près de l'époque des éléments et se dégrade de quelques km par jour ; elle est excellente pour la visualisation et la planification des passages, **pas** pour l'évitement de collisions ni le pointage de précision.
- Le **catalogue de démonstration** est synthétique : les orbites sont représentatives de chaque satellite réel (altitude, inclinaison), mais les positions ne sont *pas* réelles. Il est marqué « démo » dans l'interface et remplacé automatiquement par les données réelles. Régénérez-le avec `make demo-catalog`.

## Développement local

Prérequis : Python 3.11+, Node.js 22+.

```bash
make install    # crée .venv et installe les dépendances backend et frontend
make dev-api    # FastAPI sur http://localhost:8000 (rechargement automatique)
make dev-web    # Vite sur http://localhost:5173 (redirige /api vers :8000)
make test       # pytest + vitest
make lint       # ruff + vérification des types TypeScript
```

Sans `make` :

```bash
python3 -m venv .venv && .venv/bin/pip install -r backend/requirements-dev.txt
cd backend && ../.venv/bin/uvicorn app.main:app --reload        # terminal 1
cd frontend && npm ci && npm run dev                             # terminal 2
```

Pour servir l'interface compilée depuis l'API (comme le fait le conteneur) : lancez `npm run build` dans `frontend/`, puis démarrez l'API avec `STATIC_DIR=../frontend/dist`.

## Architecture

```
┌─────────── Navigateur ──────────┐        ┌─────────── Serveur (un conteneur) ────────────┐
│ UI React ── globe CesiumJS       │  HTTP  │ FastAPI  /api/v1  (+ sert l'UI compilée)       │
│    │                             │ ◀────▶ │   ├─ Skyfield/SGP4 : positions, traces, passages│
│    └─ Web Worker : satellite.js  │        │   ├─ Cache SQLite (groupes, éléments OMM)      │
│       SGP4 pour chaque satellite │        │   └─ Mise à jour ── CelesTrak (toutes les N h) │
└──────────────────────────────────┘        └────────────────────────────────────────────────┘
```

```
backend/            application FastAPI (Python)
  app/api.py          routes REST
  app/orbit/          analyse des éléments (TLE/OMM), propagation SGP4, passages, catalogue groupes/opérateurs
  app/sources/        client CelesTrak
  app/store.py        dépôt SQLite
  app/updater.py      mise à jour périodique + catalogue de démonstration
  tests/              tests pytest
frontend/           React + TypeScript + Vite
  src/globe/          vue CesiumJS
  src/lib/            calculs orbitaux, propagation dans le worker, formatage
  src/components/     panneaux (satellites, détails, position, données, réglages, barre de temps)
  src/i18n/           traductions (en, pt, es, fr, ru)
scripts/            générateur du catalogue de démonstration
examples/           fichiers TLE/OMM d'exemple et clients de l'API
docs/               référence de l'API, notes d'architecture, capture d'écran
```

Lisez [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) pour les choix de conception et les points d'extension (nouvelles sources de données, groupes, opérateurs, langues).

## Contribuer

Les contributions sont les bienvenues : rapports de bugs, fonctionnalités, traductions et documentation. Lisez [CONTRIBUTING.md](CONTRIBUTING.md) et le [Code de conduite](CODE_OF_CONDUCT.md). Problèmes de sécurité : voir [SECURITY.md](SECURITY.md). Les issues et PR peuvent être rédigées en français.

## Licence et remerciements

Orbitrack est distribué sous [licence MIT](LICENSE).

Il s'appuie sur d'excellents projets open source : [CesiumJS](https://cesium.com/platform/cesiumjs/) (Apache-2.0), [satellite.js](https://github.com/shashwatak/satellite-js) (MIT), [Skyfield](https://rhodesmill.org/skyfield/) et [python-sgp4](https://github.com/brandon-rhodes/python-sgp4) (MIT), [FastAPI](https://fastapi.tiangolo.com/) (MIT), [React](https://react.dev/) (MIT) et [Vite](https://vite.dev/) (MIT). Fond de carte : Natural Earth II (domaine public). Données orbitales : [CelesTrak](https://celestrak.org), du Dr T.S. Kelso.
