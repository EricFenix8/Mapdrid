#Primera isocrona desde sol en metro y andando
from datetime import datetime, timedelta

import geopandas as gpd
import r5py
from shapely import Point

from mapdrid_pipeline.prepare_gtfs import ROOT
from mapdrid_pipeline.rebuild_line3 import FULL_GTFS

OSM = ROOT / "data/raw/osm/madrid-latest.osm.pbf"
OUTPUT = ROOT / "data/processed/isochrone_sol_line3.html"

SOL = Point(-3.7035, 40.4169)  #(longitud, latitud)
DEPARTURE = datetime(2026, 5, 12, 8, 0)  #martes laborable dentro de la vigencia del GTFS
WINDOW = timedelta(hours=1)
MODES = [r5py.TransportMode.TRANSIT, r5py.TransportMode.WALK]

# Destinos conocidos, para comprobar si los tiempos son creíbles
CHECKS = {
    "Nuevos Ministerios": Point(-3.6921, 40.4466),
    "Plaza de Castilla": Point(-3.6892, 40.4669),
    "Moncloa": Point(-3.7192, 40.4349),
    "Legazpi": Point(-3.6952, 40.3912),
    "Villaverde Alto" : Point(-3.7121, 40.3412)
}


def to_points(places: dict[str, Point]) -> gpd.GeoDataFrame:
    return gpd.GeoDataFrame({"id": list(places)}, geometry=list(places.values()), crs="EPSG:4326")


if __name__ == "__main__":
    network = r5py.TransportNetwork(OSM, [FULL_GTFS])

    print("Calculando tiempos a destinos conocidos...")
    times = r5py.TravelTimeMatrix(
        network,
        origins=to_points({"Sol": SOL}),
        destinations=to_points(CHECKS),
        departure=DEPARTURE,
        departure_time_window=WINDOW,
        transport_modes=MODES,
        percentiles=[50, 90],
    )
    print(times)

    print("Calculando la isócrona...")
    isochrones = r5py.Isochrones(
        network,
        origins=SOL,
        departure=DEPARTURE,
        departure_time_window=WINDOW,
        transport_modes=MODES,
        isochrones=[15, 30, 45],
    )
    isochrones["minutes"] = isochrones["travel_time"].dt.total_seconds() / 60

    isochrones[["minutes", "geometry"]].explore(
        column="minutes",
        categorical=True,
        cmap=["green", "orange", "red"],
        style_kwds={"weight": 4},
    ).save(OUTPUT)
    print(f"Mapa guardado en {OUTPUT}")