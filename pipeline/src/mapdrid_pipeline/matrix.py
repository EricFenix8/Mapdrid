# Precalcula el tiempo de viaje entre todos los hexágonos de la rejilla
import time
from datetime import timedelta

import geopandas as gpd
import pandas as pd
import r5py

from mapdrid_pipeline.first_isochrone import DEPARTURE, MODES, OSM, WINDOW
from mapdrid_pipeline.grid import GRID
from mapdrid_pipeline.prepare_gtfs import ROOT
from mapdrid_pipeline.rebuild_line3 import FULL_GTFS

MATRIX = ROOT / "data/processed/matrix_transit_08.parquet"
MAX_MINUTES = 60
BATCH_SIZE = 500


# Tiempos desde un lote de orígenes, solo de los pares alcanzables
def compute_batch(network, origins: gpd.GeoDataFrame, destinations: gpd.GeoDataFrame) -> pd.DataFrame:
    times = r5py.TravelTimeMatrix(
        network,
        origins=origins,
        destinations=destinations,
        departure=DEPARTURE,
        departure_time_window=WINDOW,
        transport_modes=MODES,
        max_time=timedelta(minutes=MAX_MINUTES),
    )
    reachable = times.dropna(subset=["travel_time"])
    return pd.DataFrame({
        "origin": reachable["from_id"],
        "destination": reachable["to_id"],
        "minutes": reachable["travel_time"].astype("uint8"),
    })


if __name__ == "__main__":
    grid = gpd.read_parquet(GRID)
    network = r5py.TransportNetwork(OSM, [FULL_GTFS])

    start = time.perf_counter()
    batches = []
    for first in range(0, len(grid), BATCH_SIZE):
        batches.append(compute_batch(network, grid.iloc[first : first + BATCH_SIZE], grid))
        done = min(first + BATCH_SIZE, len(grid))
        print(f"{done}/{len(grid)} orígenes ({time.perf_counter() - start:.0f} s)")

    matrix = pd.concat(batches, ignore_index=True).sort_values(["origin", "minutes"])
    matrix.to_parquet(MATRIX, index=False, row_group_size=50_000)

    print(f"{len(matrix):,} pares alcanzables de {len(grid) ** 2:,} posibles")
    print(f"{MATRIX.stat().st_size / 1e6:.1f} MB en {MATRIX}")