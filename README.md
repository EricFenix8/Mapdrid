# 🗺️ Mapdrid

**English** | [Español](README.es.md)

[![CI](https://github.com/EricFenix8/Mapdrid/actions/workflows/ci.yml/badge.svg)](https://github.com/EricFenix8/Mapdrid/actions/workflows/ci.yml)

**How far can you get in Madrid in 30 minutes?** Click on the map and Mapdrid draws everywhere you can reach by metro, bus and on foot, in up to 60 minutes.

![Map of Madrid with the area reachable from one point](assets/mapdrid.png)

> 🚧 **Work in progress.** The map already works. Next up: finding meeting points and predicting realistic travel times with machine learning.

## How it works

Computing routes on demand is slow, so Mapdrid computes them in advance:

```mermaid
flowchart LR
    A[GTFS timetables<br>metro and EMT] --> C[Pipeline<br>r5py]
    B[OpenStreetMap<br>streets] --> C
    C --> D[(Travel time matrix<br>Parquet)]
    D --> E[API<br>FastAPI + DuckDB]
    E --> F[Map<br>React + MapLibre]
```

1. The **pipeline** splits Madrid into 5,567 hexagons and computes the travel time between them: 31 million pairs.
2. The **API** finds the hexagon you clicked and returns the ones within reach.
3. The **map** colours them by travel time.

## Tech stack

| Part | Tools |
|---|---|
| Pipeline | Python, r5py, GeoPandas, H3, Parquet |
| Backend | FastAPI, DuckDB, pytest, Ruff |
| Frontend | React, TypeScript, Vite, MapLibre, TanStack Query |
| CI | GitHub Actions |

## Technical decisions

**Metro line 3 is estimated.** It has no trips in the official data. I estimated the time of each segment with a linear regression on distance and copied the frequencies from line 1. To evaluate it, I held out one whole line at a time: the mean error is 20.5 s per segment, against 38.7 s when always using the average.

**The metro timetable is extended.** The published calendar ends in May 2026 and the EMT one starts in December. To combine them, I assume the metro timetable has not changed.

**Buses use timetables, not frequencies.** The EMT feed lists every departure and also the frequency of its time band. Using both would count too many buses, so I drop the frequencies.

**H3 hexagons.** Each click becomes an identifier, so an isochrone is a table lookup rather than a routing calculation.

## Limitations

- Travel times are for a weekday, departing between 8:00 and 9:00.
- Only the municipality of Madrid is covered.
- Commuter rail, light rail and intercity buses are not included yet.
- It uses scheduled times: delays and traffic are not considered yet.

## Running it locally

You need [uv](https://docs.astral.sh/uv/), Java 21 (with `JAVA_HOME` set) and Node.js 24.

**1. Download the data**

| File | Folder | Source |
|---|---|---|
| `google_transit_M4.zip` | `data/raw/gtfs/` | [CRTM open data](https://datos.crtm.es/) |
| `gtfs_emt.zip` | `data/raw/gtfs/` | [EMT open data](https://datos.emtmadrid.es/dataset/gtfs-de-emtmadrid) |
| `madrid-latest.osm.pbf` | `data/raw/osm/` | [Geofabrik](https://download.geofabrik.de/europe/spain/madrid-latest.osm.pbf) |

**2. Build the matrix** (about 25 minutes)

```bash
cd pipeline
uv sync
uv run python -m mapdrid_pipeline.prepare_gtfs
uv run python -m mapdrid_pipeline.rebuild_line3
uv run python -m mapdrid_pipeline.prepare_bus
uv run python -m mapdrid_pipeline.grid
uv run python -m mapdrid_pipeline.matrix --max-memory 4G
```

**3. Start the API**, from the project root

```bash
cd backend
uv run fastapi dev app/main.py
```

**4. Start the map**, in another terminal and from the project root

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. The API docs are at http://127.0.0.1:8000/docs.

**Tests:** `uv run pytest` in `backend` and `npm test` in `frontend`.

### EMT data collector (optional)

Every minute it saves the predicted arrivals at 12 stops, to train the future model. It needs a free [MobilityLabs](https://mobilitylabs.emtmadrid.es) account and a `.env` file in the project root with `EMT_EMAIL` and `EMT_PASSWORD`.

```bash
cd pipeline
uv run --env-file ../.env python -m mapdrid_pipeline.collect_emt
```

## Roadmap

- [x] Isochrones by metro and on foot
- [x] EMT buses and real data collection
- [ ] Meeting point for several people
- [ ] Transport mode comparison
- [ ] Isochrones at different times of day
- [ ] Realistic travel times with machine learning
- [ ] Assistant with a local LLM
- [ ] Public deployment

## Data and credits

- Metro: [Powered by CRTM](http://www.crtm.es/)
- Buses: [Powered by EMT de Madrid](http://www.emtmadrid.es)
- Streets: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL licence

I used Claude for building the frontend.