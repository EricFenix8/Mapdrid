# Carga la red de Madrid: calles, metro y autobuses
import filecmp
from pathlib import Path

import r5py
from r5py.util import Config

from mapdrid_pipeline.config import OSM
from mapdrid_pipeline.prepare_bus import CLEAN_BUS
from mapdrid_pipeline.rebuild_line3 import FULL_GTFS


# r5py guarda una copia de cada archivo según su nombre y no la renueva si el contenido cambia.
# Borramos la copia antigua para que vuelva a leer el nuestro
def discard_stale_copy(path: Path) -> None:
    cached = Path(Config().CACHE_DIR) / path.name
    if cached.exists() and not filecmp.cmp(path, cached, shallow=False):
        cached.unlink()


def load_network() -> r5py.TransportNetwork:
    for path in [OSM, FULL_GTFS, CLEAN_BUS]:
        discard_stale_copy(path)
    return r5py.TransportNetwork(OSM, [FULL_GTFS, CLEAN_BUS])