from datetime import datetime, timedelta
from pathlib import Path

import r5py


ROOT = Path(__file__).resolve().parents[3]
OSM = ROOT / "data/raw/osm/madrid-latest.osm.pbf"
DEPARTURE = datetime(2027, 1, 12, 8, 0)  #martes laborable con servicio de metro y bus
WINDOW = timedelta(hours=1)
MODES = [r5py.TransportMode.TRANSIT, r5py.TransportMode.WALK]