#Reconstruccion de la línea 3, que aparece sin viajes en el GTFS del CRTM

#Los tiempos entre estaciones son ESTIMADOS a partir de las demás líneas,
#y las frecuencias se copian de la línea 1. No son datos oficiales
import zipfile

import geopandas as gpd
import numpy as np
import pandas as pd

from mapdrid_pipeline.prepare_gtfs import CLEAN_GTFS, ROOT

FULL_GTFS = ROOT / "data/processed/gtfs/metro_with_line3.zip"

LINE_3 = "4__3___"
CALENDAR_END = "20271231"  # mismo final que el GTFS de la EMT
REFERENCE_LINE = "4__1___"  # línea de la que copiamos las frecuencias
WEEKDAY = "4_I14"

# De Moncloa a Villaverde Alto, en orden
LINE_3_STOPS = [f"par_4_{n}" for n in [*range(53, 42, -1), *range(267, 274)]]

#Se leen todas las tablas como texto para evitar alterar algun valor al copiarlas
def read_tables(path) -> dict[str, pd.DataFrame]:
    with zipfile.ZipFile(path) as z:
        return {
            name: pd.read_csv(z.open(name), dtype=str, keep_default_na=False, encoding="utf-8-sig")
            for name in z.namelist()
        }

#Añade columnas x,y en metros para poder medir distancias
def add_metric_coordinates(stops: pd.DataFrame) -> pd.DataFrame:
    points = gpd.GeoSeries(
        gpd.points_from_xy(stops["stop_lon"].astype(float), stops["stop_lat"].astype(float)),
        crs="EPSG:4326",
    ).to_crs("EPSG:25830")
    return stops.assign(x=points.x.to_numpy(), y=points.y.to_numpy())

#Una fila por tramo entre estaciones consecutivas: línea, metros y segundos
def build_segments(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    stops = add_metric_coordinates(tables["stops.txt"])
    trips = tables["trips.txt"].query("service_id == @WEEKDAY")
    rows = (
        trips[["route_id", "trip_id"]]
        .merge(tables["stop_times.txt"], on="trip_id")
        .merge(stops[["stop_id", "x", "y"]], on="stop_id")
    )
    rows["stop_sequence"] = rows["stop_sequence"].astype(int)
    rows["time"] = pd.to_timedelta(rows["arrival_time"]).dt.total_seconds()
    rows = rows.sort_values(["trip_id", "stop_sequence"])

    # shift() trae los valores de la parada anterior del mismo viaje
    previous = rows.groupby("trip_id")[["x", "y", "time"]].shift()
    rows["meters"] = np.hypot(rows["x"] - previous["x"], rows["y"] - previous["y"])
    rows["seconds"] = rows["time"] - previous["time"]
    return rows.dropna(subset=["seconds"])[["route_id", "meters", "seconds"]]

#Ajusta segundos = slope * metros + intercept
def fit(segments: pd.DataFrame) -> tuple[float, float]:
    slope, intercept = np.polyfit(segments["meters"], segments["seconds"], deg=1)
    return slope, intercept

#Error medio (s) del modelo y de la línea base, dejando fuera una línea cada vez
def evaluate(segments: pd.DataFrame) -> tuple[float, float]:
    model_errors, baseline_errors = [], []
    for route in segments["route_id"].unique():
        train = segments[segments["route_id"] != route]
        test = segments[segments["route_id"] == route]
        slope, intercept = fit(train)
        model_errors.extend((slope * test["meters"] + intercept - test["seconds"]).abs())
        baseline_errors.extend((train["seconds"].mean() - test["seconds"]).abs())
    return float(np.mean(model_errors)), float(np.mean(baseline_errors))

#Convierte segundos a HH:MM:SS
def to_gtfs_time(seconds: float) -> str:
    total = round(seconds)
    return f"{total // 3600:02d}:{total % 3600 // 60:02d}:{total % 60:02d}"

#Devuelve las tablas con los viajes, tiempos y frecuencias de la línea 3 añadidos
def add_line_3(tables: dict[str, pd.DataFrame], slope: float, intercept: float) -> dict[str, pd.DataFrame]:
    """Devuelve las tablas con los viajes, tiempos y frecuencias de la línea 3 añadidos."""
    stops = add_metric_coordinates(tables["stops.txt"]).set_index("stop_id")
    trips, stop_times, frequencies = [], [], []

    # Por cada viaje de la línea 1 (tipo de día y sentido) creamos uno equivalente de la 3
    reference = tables["trips.txt"].query("route_id == @REFERENCE_LINE")
    for _, trip in reference.iterrows():
        outbound = trip["direction_id"] == "0"
        sequence = LINE_3_STOPS if outbound else LINE_3_STOPS[::-1]
        trip_id = f"estimated_L3_{trip['service_id']}_{trip['direction_id']}"

        trips.append({
            "route_id": LINE_3,
            "service_id": trip["service_id"],
            "trip_id": trip_id,
            "trip_headsign": stops.loc[sequence[-1], "stop_name"],
            "direction_id": trip["direction_id"],
        })

        # Distancia de cada tramo -> tiempo predicho -> tiempo acumulado
        xy = stops.loc[sequence, ["x", "y"]].to_numpy()
        meters = np.hypot(*np.diff(xy, axis=0).T)
        elapsed = np.concatenate([[0], np.cumsum(slope * meters + intercept)])
        for position, (stop_id, seconds) in enumerate(zip(sequence, elapsed)):
            time = to_gtfs_time(seconds)
            stop_times.append({
                "trip_id": trip_id, "arrival_time": time, "departure_time": time,
                "stop_id": stop_id, "stop_sequence": str(position),
            })

        copied = tables["frequencies.txt"].query("trip_id == @trip.trip_id")
        frequencies.append(copied.assign(trip_id=trip_id))

    def append(name: str, new: pd.DataFrame) -> pd.DataFrame:
        return pd.concat([tables[name], new], ignore_index=True).fillna("")

    return tables | {
        "trips.txt": append("trips.txt", pd.DataFrame(trips)),
        "stop_times.txt": append("stop_times.txt", pd.DataFrame(stop_times)),
        "frequencies.txt": append("frequencies.txt", pd.concat(frequencies)),
    }

#El calendario del metro acaba en mayo de 2026 asi que suponemos que el horario sigue igual hasta end_date
def extend_calendar(tables: dict[str, pd.DataFrame], end_date: str) -> dict[str, pd.DataFrame]:
    return tables | {"calendar.txt": tables["calendar.txt"].assign(end_date=end_date)}

def write_tables(tables: dict[str, pd.DataFrame], path) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, table in tables.items():
            z.writestr(name, table.to_csv(index=False))


if __name__ == "__main__":
    tables = read_tables(CLEAN_GTFS)

    names = tables["stops.txt"].set_index("stop_id").loc[LINE_3_STOPS, "stop_name"]
    print("Recorrido:", " > ".join(names))

    segments = build_segments(tables)
    model_error, baseline_error = evaluate(segments)
    print(f"Error medio por tramo: modelo {model_error:.1f} s | línea base {baseline_error:.1f} s")

    slope, intercept = fit(segments)
    print(f"segundos = {slope:.4f} * metros + {intercept:.1f}")

    full = extend_calendar(add_line_3(tables, slope, intercept), CALENDAR_END)
    line_3 = full["stop_times.txt"].query("trip_id == 'estimated_L3_4_I14_0'")
    print("Moncloa - Villaverde Alto:", line_3["arrival_time"].iloc[-1])
    write_tables(full, FULL_GTFS)
    print(f"GTFS completo en {FULL_GTFS}")