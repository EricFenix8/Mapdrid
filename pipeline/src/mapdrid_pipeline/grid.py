# Cubre el municipio de Madrid con una rejilla de hexágonos H3
import geopandas as gpd
import h3
from shapely import Point

from mapdrid_pipeline.first_isochrone import OSM
from mapdrid_pipeline.prepare_gtfs import ROOT

GRID = ROOT / "data/processed/grid.parquet"
RESOLUTION = 9  # hexágonos de unos 0,1 km² (200 m de lado)


# Extrae de OpenStreetMap el límite del municipio de Madrid
def load_boundary():
    boundary = gpd.read_file(
        OSM,
        layer="multipolygons",
        where="boundary='administrative' AND admin_level='8' AND name='Madrid'",
    )
    if len(boundary) != 1:
        raise ValueError(f"Se esperaba 1 límite municipal y hay {len(boundary)}")
    return boundary.geometry.iloc[0]


# Centro del hexágono. H3 devuelve (lat, lon) y shapely espera (lon, lat)
def cell_to_point(cell: str) -> Point:
    lat, lon = h3.cell_to_latlng(cell)
    return Point(lon, lat)


# Una fila por hexágono, con su identificador y su centro
def build_grid(boundary, resolution: int) -> gpd.GeoDataFrame:
    cells = sorted(h3.geo_to_cells(boundary, resolution))
    return gpd.GeoDataFrame({"id": cells}, geometry=[cell_to_point(c) for c in cells], crs="EPSG:4326")


if __name__ == "__main__":
    grid = build_grid(load_boundary(), RESOLUTION)
    grid.to_parquet(GRID)
    print(f"{len(grid)} hexágonos guardados en {GRID}")