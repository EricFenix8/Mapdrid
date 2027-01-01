# Prepara el GTFS de los autobuses de la EMT para r5py

# Cada viaje de este GTFS es una salida real, pero frequencies.txt le asigna además
# la frecuencia de toda su franja. Si dejamos las dos cosas, los autobuses se cuentan
# varias veces, así que nos quedamos solo con los horarios
from mapdrid_pipeline.config import ROOT
from mapdrid_pipeline.rebuild_line3 import read_tables, write_tables

RAW_BUS = ROOT / "data/raw/gtfs/gtfs_emt.zip"
CLEAN_BUS = ROOT / "data/processed/gtfs/emt.zip"


def to_seconds(times):
    parts = times.str.split(":", expand=True).astype(int)
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


# Proporción de viajes cuya primera salida cae dentro de su franja de frecuencia
def share_inside_band(tables) -> float:
    stop_times = tables["stop_times.txt"]
    first_stops = stop_times[stop_times["stop_sequence"] == "1"]
    rows = tables["frequencies.txt"].merge(first_stops, on="trip_id")
    departure = to_seconds(rows["departure_time"])
    inside = (departure >= to_seconds(rows["start_time"])) & (departure <= to_seconds(rows["end_time"]))
    return float(inside.mean())


if __name__ == "__main__":
    tables = read_tables(RAW_BUS)
    share = share_inside_band(tables)
    print(f"Viajes con la salida dentro de su franja: {share:.1%}")
    if share < 0.99:
        raise ValueError("Las salidas no son horarios reales: revisa el GTFS antes de quitar las frecuencias")

    del tables["frequencies.txt"]
    write_tables(tables, CLEAN_BUS)
    print(f"{len(tables['trips.txt']):,} viajes y {len(tables['stops.txt']):,} paradas en {CLEAN_BUS}")