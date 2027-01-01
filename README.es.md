# 🗺️ Mapdrid

[English](README.md) | **Español**

[![CI](https://github.com/EricFenix8/Mapdrid/actions/workflows/ci.yml/badge.svg)](https://github.com/EricFenix8/Mapdrid/actions/workflows/ci.yml)

**¿Hasta dónde llegas en Madrid en 30 minutos?** Haz clic en el mapa y Mapdrid dibuja todo lo que puedes alcanzar en metro, autobús y andando, en hasta 60 minutos.

![Mapa de Madrid con la zona alcanzable desde un punto](assets/mapdrid.png)

> 🚧 **En desarrollo.** El mapa ya funciona. Lo siguiente es calcular puntos de encuentro y predecir tiempos realistas con machine learning.

## Cómo funciona

Calcular rutas en el momento es lento, así que Mapdrid las calcula por adelantado:

```mermaid
flowchart LR
    A[Horarios GTFS<br>metro y EMT] --> C[Pipeline<br>r5py]
    B[Calles de<br>OpenStreetMap] --> C
    C --> D[(Matriz de tiempos<br>Parquet)]
    D --> E[API<br>FastAPI + DuckDB]
    E --> F[Mapa<br>React + MapLibre]
```

1. El **pipeline** divide Madrid en 5.567 hexágonos y calcula cuánto se tarda entre ellos: 31 millones de pares.
2. La **API** busca el hexágono del clic y devuelve los que están a su alcance.
3. El **mapa** los colorea según el tiempo de viaje.

## Tecnologías

| Parte | Herramientas |
|---|---|
| Pipeline | Python, r5py, GeoPandas, H3, Parquet |
| Backend | FastAPI, DuckDB, pytest, Ruff |
| Frontend | React, TypeScript, Vite, MapLibre, TanStack Query |
| CI | GitHub Actions |

## Decisiones técnicas

**La línea 3 de metro está estimada.** Aparece sin viajes en los datos oficiales. Estimé el tiempo de cada tramo con una regresión lineal sobre la distancia y copié las frecuencias de la línea 1. Para evaluarla, dejé fuera una línea completa cada vez: el error medio es de 20,5 s por tramo, frente a 38,7 s si se usa siempre la media.

**El horario del metro está prolongado.** El calendario publicado termina en mayo de 2026 y el de la EMT empieza en diciembre. Para combinarlos, supongo que el horario del metro no ha cambiado.

**Los autobuses usan horarios, no frecuencias.** El GTFS de la EMT incluye cada salida y, además, la frecuencia de su franja. Usar las dos cosas contaría autobuses de más, así que descarto las frecuencias.

**Hexágonos H3.** Cada clic se convierte en un identificador, así que una isócrona es una búsqueda en una tabla y no un cálculo de rutas.

## Limitaciones

- Los tiempos son de un laborable, con salida entre las 8:00 y las 9:00.
- Solo cubre el municipio de Madrid.
- Todavía no incluye Cercanías, Metro Ligero ni autobuses interurbanos.
- Usa horarios teóricos: aún no tiene en cuenta retrasos ni tráfico.

## Ejecutarlo en local

Necesitas [uv](https://docs.astral.sh/uv/), Java 21 (con `JAVA_HOME` configurado) y Node.js 24.

**1. Descarga los datos**

| Archivo | Carpeta | Origen |
|---|---|---|
| `google_transit_M4.zip` | `data/raw/gtfs/` | [Datos abiertos del CRTM](https://datos.crtm.es/) |
| `gtfs_emt.zip` | `data/raw/gtfs/` | [Datos abiertos de la EMT](https://datos.emtmadrid.es/dataset/gtfs-de-emtmadrid) |
| `madrid-latest.osm.pbf` | `data/raw/osm/` | [Geofabrik](https://download.geofabrik.de/europe/spain/madrid-latest.osm.pbf) |

**2. Genera la matriz** (unos 25 minutos)

```bash
cd pipeline
uv sync
uv run python -m mapdrid_pipeline.prepare_gtfs
uv run python -m mapdrid_pipeline.rebuild_line3
uv run python -m mapdrid_pipeline.prepare_bus
uv run python -m mapdrid_pipeline.grid
uv run python -m mapdrid_pipeline.matrix --max-memory 4G
```

**3. Arranca la API**, desde la raíz

```bash
cd backend
uv run fastapi dev app/main.py
```

**4. Arranca el mapa**, en otra terminal y desde la raíz

```bash
cd frontend
npm ci
npm run dev
```

Abre http://localhost:5173. La documentación de la API está en http://127.0.0.1:8000/docs.

**Tests:** `uv run pytest` en `backend` y `npm test` en `frontend`.

### Recolector de datos de la EMT (opcional)

Guarda cada minuto las llegadas previstas en 12 paradas, para entrenar el futuro modelo. Necesita una cuenta gratuita de [MobilityLabs](https://mobilitylabs.emtmadrid.es) y un archivo `.env` en la raíz con `EMT_EMAIL` y `EMT_PASSWORD`.

```bash
cd pipeline
uv run --env-file ../.env python -m mapdrid_pipeline.collect_emt
```

## Hoja de ruta

- [x] Isócronas en metro y andando
- [x] Autobuses de la EMT y recogida de datos reales
- [ ] Punto de encuentro entre varias personas
- [ ] Comparación de modos de transporte
- [ ] Isócronas a distintas horas
- [ ] Tiempos realistas con machine learning
- [ ] Asistente con un LLM local
- [ ] Despliegue público

## Datos y créditos

- Metro: [Powered by CRTM](http://www.crtm.es/)
- Autobuses: [Powered by EMT de Madrid](http://www.emtmadrid.es)
- Calles: © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), licencia ODbL

He usado Claude para hacer el frontend.