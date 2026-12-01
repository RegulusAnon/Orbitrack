<div align="center">

# 🛰️ Orbitrack

**Rastreador de satélites em tempo real, open-source e auto-hospedável** — globo 3D, mapa 2D, órbitas, ground track, previsão de passagens e API REST.

[![CI](https://github.com/RegulusAnon/orbitrack/actions/workflows/ci.yml/badge.svg)](https://github.com/RegulusAnon/orbitrack/actions/workflows/ci.yml)
[![Licença: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-3776AB)
![Node](https://img.shields.io/badge/node-22-339933)
![Docker](https://img.shields.io/badge/docker-compose-2496ED)

[English](README.md) · **Português** · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md)

![Captura de tela do Orbitrack](docs/screenshot.png)

</div>

## Sumário

- [Funcionalidades](#funcionalidades)
- [Início rápido (Docker)](#início-rápido-docker)
- [Usando o aplicativo](#usando-o-aplicativo)
- [Configuração](#configuração)
- [API REST](#api-rest)
- [Fontes de dados e precisão](#fontes-de-dados-e-precisão)
- [Desenvolvimento local](#desenvolvimento-local)
- [Arquitetura](#arquitetura)
- [Como contribuir](#como-contribuir)
- [Licença e créditos](#licença-e-créditos)

## Funcionalidades

- **Globo 3D e mapa 2D interativos** (CesiumJS): alterne entre 3D, 2D e vista Columbus; sombreamento dia/noite.
- **Posições em tempo real** de milhares de satélites, propagadas com **SGP4/SDP4** em um Web Worker (satellite.js), para que a interface continue fluida mesmo com a constelação Starlink completa.
- Para o satélite selecionado: **órbita**, **ground track** (traço no solo) passado e futuro, **área de cobertura**, linha de visada até a sua localização e câmera que "segue" o satélite.
- **Painel de detalhes**: latitude, longitude, altitude, velocidade, iluminação/eclipse, período, apogeu, perigeu, inclinação, excentricidade, idade dos elementos, operador, grupos e exportação de TLE.
- **Sua localização** (geolocalização do navegador, clique no globo ou coordenadas manuais): azimute, elevação, distância e **próximas passagens** (nascer, culminação, ocaso, duração); clique em uma passagem para ir até ela.
- **Controle do tempo**: modo ao vivo, pausa, avanço e retrocesso acelerados (até 1 h por segundo, nos dois sentidos), linha do tempo arrastável e "ir para data".
- **Busca e filtros** por nome, NORAD ID, designador internacional, grupo/categoria e operador; resultados fora dos grupos carregados são buscados no catálogo do servidor.
- **Atualização automática dos dados** a partir do [CelesTrak](https://celestrak.org) (estações, mais brilhantes, GPS, Galileo, GLONASS, BeiDou, meteorologia, ciência, radioamador, Starlink… qualquer grupo pode ser adicionado), com cache local em SQLite — o app continua funcionando offline.
- **Upload manual** de TLE (2 ou 3 linhas), OMM JSON ou OMM CSV, e **importação com um clique** de qualquer grupo do CelesTrak.
- **Números de catálogo à prova de futuro**: os dados são tratados como CCSDS OMM, então NORAD IDs de 6 dígitos (atribuídos desde julho de 2026, que não cabem mais no formato TLE) são suportados.
- **API REST** com documentação OpenAPI/Swagger: posições (uma ou várias), ground tracks, passagens, elementos orbitais, busca.
- **Interface responsiva**, tema claro/escuro e interface em **5 idiomas** (English, Português, Español, Français, Русский).
- **Catálogo de demonstração pré-carregado** (~57 satélites conhecidos) para você ver algo já na primeira execução, mesmo sem Internet.
- Um contêiner, um comando: `docker compose up`.

## Início rápido (Docker)

Requisitos: [Docker](https://docs.docker.com/get-docker/) com o plugin Compose.

```bash
git clone https://github.com/RegulusAnon/orbitrack.git
cd orbitrack
docker compose up -d
```

Abra **http://localhost:8080**. A documentação da API fica em **http://localhost:8080/docs**.

Na primeira execução o catálogo de demonstração aparece imediatamente; em cerca de um minuto o servidor baixa os elementos atuais do CelesTrak e o substitui. Os dados ficam no volume Docker `orbitrack-data`.

Configuração opcional:

```bash
cp .env.example .env   # edite e depois:
docker compose up -d   # recria o contêiner com as novas configurações
```

Comandos úteis: `docker compose logs -f`, `git pull && docker compose up -d --build` (atualizar), `docker compose down` (parar).

Sem Compose:

```bash
docker build -t orbitrack .
docker run -d -p 8080:8000 -v orbitrack-data:/data --name orbitrack orbitrack
```

## Usando o aplicativo

| Onde | O que fazer |
| --- | --- |
| Aba **Satélites** | Buscar por nome / NORAD ID / operador, ligar e desligar grupos, filtrar por operador, clicar em um satélite para selecioná-lo. |
| Aba **Local** | Usar a localização do dispositivo, escolher um ponto no globo ou digitar coordenadas. Guardado apenas no seu navegador. |
| Aba **Dados** | Importar um grupo do CelesTrak (ex.: `oneweb`, `geo`, `iridium-NEXT`), enviar texto ou arquivos TLE/OMM, atualizar ou excluir grupos. |
| Aba **Ajustes** | Idioma, tema, nomes dos satélites, sombreamento dia/noite, sobreposições de órbita / ground track / cobertura. |
| Barra superior | Botão **Ao vivo**, horário da simulação (clique para ir a uma data), pausa e aceleração do tempo (◀ = para trás). |
| Parte inferior | Relógio e linha do tempo do Cesium: arraste para navegar no tempo; botões de vista inicial e modos 3D/2D/Columbus. |
| Painel de detalhes | Estado ao vivo, ângulos de visada a partir da sua localização, parâmetros orbitais, próximas passagens (clique para ir até uma), *Seguir* e *Copiar TLE*. |

Cores dos pontos: **LEO** (ciano), **MEO** (amarelo), **GEO** (laranja), **HEO** (rosa). O satélite selecionado pode ser compartilhado pela URL (`?sat=25544`).

### Exemplo: acompanhar a ISS e saber quando ela passa sobre você

1. Abra a aba **Local** e clique em *Usar minha localização* (ou digite, por exemplo, `-23.55`, `-46.63`).
2. Na aba **Satélites**, busque `ISS` e clique nela.
3. O painel de detalhes lista as próximas passagens; clique em uma e use **10×** para vê-la cruzar o seu céu.

### Exemplo: enviar seus próprios elementos orbitais

Cole isto em **Dados → Enviar TLE / OMM** (nome do grupo `meus-sats`):

```
ISS (ZARYA)
1 25544U 98067A   19343.69339541  .00001764  00000-0  38792-4 0  9991
2 25544  51.6439 211.2001 0007417  17.6667  85.6398 15.50103472202482
```

Há mais exemplos em [`examples/`](examples).

## Configuração

Todas as configurações são variáveis de ambiente (ou entradas no `.env`). Veja [`.env.example`](.env.example) para a lista completa e comentada.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `ORBITRACK_PORT` | `8080` | Porta do host publicada pelo Docker Compose. |
| `CELESTRAK_GROUPS` | `stations,visual,gps-ops,galileo,glo-ops,beidou,weather,science,amateur,starlink` | Grupos do CelesTrak baixados e mantidos atualizados. |
| `TLE_REFRESH_HOURS` | `12` | Intervalo de atualização (mínimo de 2 h, conforme a política de uso do CelesTrak). |
| `FETCH_ON_STARTUP` | `true` | Baixar grupos desatualizados ao iniciar o servidor. |
| `DEFAULT_GROUPS` | `stations,visual` | Grupos exibidos no globo na primeira visita de um usuário. |
| `PRELOAD_DEMO` | `true` | Carregar o catálogo de demonstração quando o cache estiver vazio. |
| `ADMIN_TOKEN` | *(vazio)* | Se definido, upload/importação/atualização/exclusão exigem `Authorization: Bearer <token>`. **Defina em servidores públicos.** |
| `IMAGERY_PROVIDER` | `naturalearth` | Mapa base: `naturalearth` (incluso, offline), `osm`, `custom` ou `ion`. |
| `IMAGERY_URL` / `IMAGERY_CREDIT` | *(vazio)* | Modelo de URL de tiles XYZ e atribuição para `custom`. |
| `CESIUM_ION_TOKEN` | *(vazio)* | Apenas para `IMAGERY_PROVIDER=ion` (imagens Bing via Cesium ion). |
| `SATCAT_ENRICH` | `false` | Adicionar proprietário/tipo/data de lançamento a partir do SATCAT CSV do CelesTrak. |
| `CORS_ORIGINS` | `*` | Origens permitidas para a API. |
| `DATA_DIR` | `/data` (Docker) | Local do cache SQLite. |
| `LOG_LEVEL` | `INFO` | Nível de log do Python. |

> **Sobre `osm`:** os servidores públicos de tiles do OpenStreetMap têm uma [política de uso](https://operations.osmfoundation.org/policies/tiles/) que proíbe uso intenso. Em instalações movimentadas, use seu próprio servidor de tiles com `custom`.

## API REST

Caminho base: `/api/v1`. Documentação interativa: `/docs` (Swagger UI) e `/redoc`. Horários em ISO 8601 (UTC se nenhum fuso for informado).

| Método e caminho | Descrição |
| --- | --- |
| `GET /health` | Status, versão, número de satélites. |
| `GET /satellites?q=&group=&operator=&limit=&offset=` | Buscar no catálogo. |
| `GET /satellites/elements?group=&ids=` | Elementos OMM completos (para propagação no cliente). |
| `GET /satellites/{norad_id}` | Metadados, elementos, parâmetros orbitais derivados, TLE. |
| `GET /satellites/{norad_id}/tle` | Elementos como texto TLE de 3 linhas. |
| `GET /satellites/{norad_id}/position?time=&lat=&lon=&alt_m=` | Posição/velocidade (geodésica, ECEF, ECI) e ângulos de visada. |
| `GET /positions?ids=25544,20580&group=&time=` | Posições de vários satélites de uma vez. |
| `GET /satellites/{norad_id}/track?start=&minutes=&step=` | Ground track. |
| `GET /satellites/{norad_id}/passes?lat=&lon=&alt_m=&days=&min_elevation=` | Previsão de passagens. |
| `GET /groups`, `GET /groups/catalog`, `GET /operators` | Grupos em cache, grupos importáveis do CelesTrak, operadores. |
| `POST /groups/import` `{"group": "oneweb"}` | Importar um grupo do CelesTrak 🔒 |
| `POST /groups/{id}/refresh`, `DELETE /groups/{id}` | Atualizar / excluir um grupo 🔒 |
| `POST /elements` (multipart: `text` ou `file`, `group`) | Enviar TLE / OMM JSON / OMM CSV 🔒 |

🔒 = exige `ADMIN_TOKEN` quando ele estiver configurado.

```bash
# Onde está a ISS agora, e ela está acima do horizonte em São Paulo?
curl "http://localhost:8080/api/v1/satellites/25544/position?lat=-23.55&lon=-46.63"

# Próximas passagens da ISS acima de 20° sobre Paris nos próximos 3 dias
curl "http://localhost:8080/api/v1/satellites/25544/passes?lat=48.85&lon=2.35&days=3&min_elevation=20"

# Posições de todos os satélites GPS em um instante
curl "http://localhost:8080/api/v1/positions?group=gps-ops&time=2026-12-24T18:00:00Z"

# Enviar um arquivo TLE para o grupo "meus-sats"
curl -F group=meus-sats -F file=@examples/sample-tle.txt http://localhost:8080/api/v1/elements
```

Clientes em Python e JavaScript estão em [`examples/`](examples); mais detalhes em [`docs/API.md`](docs/API.md).

## Fontes de dados e precisão

- Os **elementos orbitais** vêm do [CelesTrak](https://celestrak.org/NORAD/elements/) (dados GP públicos da Força Espacial dos EUA), obtidos em formato OMM JSON. Respeite a [política de uso do CelesTrak](https://celestrak.org/usage-policy.php): o Orbitrack nunca baixa o mesmo grupo mais de uma vez a cada 2 horas.
- A **propagação** usa SGP4/SDP4: [satellite.js](https://github.com/shashwatak/satellite-js) no navegador, [python-sgp4](https://github.com/brandon-rhodes/python-sgp4) + [Skyfield](https://rhodesmill.org/skyfield/) no servidor (passagens, API). A precisão do SGP4 costuma ser da ordem de um quilômetro perto da época dos elementos e piora alguns km por dia; é ótima para visualização e planejamento de passagens, **não** para evitar colisões ou apontamento de precisão.
- O **catálogo de demonstração** é sintético: as órbitas são representativas de cada satélite real (altitude, inclinação), mas as posições *não* são reais. Ele aparece como "demo" na interface e é substituído automaticamente por dados reais. Gere-o novamente com `make demo-catalog`.

## Desenvolvimento local

Requisitos: Python 3.11+, Node.js 22+.

```bash
make install    # cria .venv e instala as dependências do backend e do frontend
make dev-api    # FastAPI em http://localhost:8000 (recarga automática)
make dev-web    # Vite em http://localhost:5173 (encaminha /api para :8000)
make test       # pytest + vitest
make lint       # ruff + verificação de tipos TypeScript
```

Sem `make`:

```bash
python3 -m venv .venv && .venv/bin/pip install -r backend/requirements-dev.txt
cd backend && ../.venv/bin/uvicorn app.main:app --reload        # terminal 1
cd frontend && npm ci && npm run dev                             # terminal 2
```

Para servir a interface compilada pela API (como faz o contêiner): rode `npm run build` em `frontend/` e inicie a API com `STATIC_DIR=../frontend/dist`.

## Arquitetura

```
┌─────────── Navegador ───────────┐        ┌─────────── Servidor (um contêiner) ───────────┐
│ UI React ── globo CesiumJS       │  HTTP  │ FastAPI  /api/v1  (+ serve a UI compilada)     │
│    │                             │ ◀────▶ │   ├─ Skyfield/SGP4: posições, tracks, passagens│
│    └─ Web Worker: satellite.js   │        │   ├─ Cache SQLite (grupos, elementos OMM)      │
│       SGP4 para cada satélite    │        │   └─ Atualizador ── CelesTrak (a cada N horas) │
└──────────────────────────────────┘        └────────────────────────────────────────────────┘
```

```
backend/            app FastAPI (Python)
  app/api.py          rotas REST
  app/orbit/          parsing de elementos (TLE/OMM), propagação SGP4, passagens, catálogo de grupos/operadores
  app/sources/        cliente do CelesTrak
  app/store.py        repositório SQLite
  app/updater.py      atualização periódica + catálogo de demonstração
  tests/              testes pytest
frontend/           React + TypeScript + Vite
  src/globe/          visualização CesiumJS
  src/lib/            matemática orbital, propagação no worker, formatação
  src/components/     painéis (satélites, detalhes, local, dados, ajustes, barra de tempo)
  src/i18n/           traduções (en, pt, es, fr, ru)
scripts/            gerador do catálogo de demonstração
examples/           arquivos TLE/OMM de exemplo e clientes da API
docs/               referência da API, notas de arquitetura, captura de tela
```

Leia [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) para as decisões de projeto e pontos de extensão (novas fontes de dados, grupos, operadores, idiomas).

## Como contribuir

Contribuições são bem-vindas — relatos de bugs, funcionalidades, traduções e documentação. Leia o [CONTRIBUTING.md](CONTRIBUTING.md) e o [Código de Conduta](CODE_OF_CONDUCT.md). Questões de segurança: veja [SECURITY.md](SECURITY.md). Issues e PRs podem ser escritos em português.

## Licença e créditos

O Orbitrack é distribuído sob a [Licença MIT](LICENSE).

Ele se apoia em excelentes projetos open-source: [CesiumJS](https://cesium.com/platform/cesiumjs/) (Apache-2.0), [satellite.js](https://github.com/shashwatak/satellite-js) (MIT), [Skyfield](https://rhodesmill.org/skyfield/) e [python-sgp4](https://github.com/brandon-rhodes/python-sgp4) (MIT), [FastAPI](https://fastapi.tiangolo.com/) (MIT), [React](https://react.dev/) (MIT) e [Vite](https://vite.dev/) (MIT). Mapa base: Natural Earth II (domínio público). Dados orbitais: [CelesTrak](https://celestrak.org), do Dr. T.S. Kelso.
