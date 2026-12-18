# Isocrona instantánea: lee la matriz precalculada en vez de calcular rutas
import time

import duckdb
import geopandas as gpd
import h3
import pandas as pd
from shapely.geometry import shape

from mapdrid_pipeline.grid import RESOLUTION
from mapdrid_pipeline.matrix import MATRIX
from mapdrid_pipeline.prepare_gtfs import ROOT

OUTPUT = ROOT / "data/processed/isochrone_h3.html"


#Hexágonos alcanzables desde un punto, con los minutos que se tarda
def reachable_from(lat: float, lon: float, max_minutes: int) -> pd.DataFrame:
    origin = h3.latlng_to_cell(lat, lon, RESOLUTION)
    return duckdb.execute(
        """
        SELECT destination, minutes
        FROM read_parquet(?)
        WHERE origin = ? AND minutes <= ?
        """,
        [str(MATRIX), origin, max_minutes],
    ).df()


if __name__ == "__main__":
    start = time.perf_counter()
    cells = reachable_from(40.4169, -3.7035, max_minutes=45)
    print(f"{len(cells)} hexágonos en {(time.perf_counter() - start) * 1000:.0f} ms")

    cells["band"] = pd.cut(cells["minutes"], [-1, 15, 30, 45], labels=["0-15", "16-30", "31-45"]).astype(str)
    hexagons = gpd.GeoDataFrame(
        cells,
        geometry=[shape(h3.cells_to_geo([cell])) for cell in cells["destination"]],
        crs="EPSG:4326",
    )
    hexagons.explore(
        column="band", cmap=["green", "orange", "red"], style_kwds={"weight": 0, "fillOpacity": 0.5}
    ).save(OUTPUT)
    print(f"Mapa guardado en {OUTPUT}")