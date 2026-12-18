from datetime import datetime, timedelta
from pathlib import Path

import r5py


ROOT = Path(__file__).resolve().parents[3]
OSM = ROOT / "data/raw/osm/madrid-latest.osm.pbf"
DEPARTURE = datetime(2026, 5, 12, 8, 0)  #martes laborable dentro de la vigencia del GTFS
WINDOW = timedelta(hours=1)
MODES = [r5py.TransportMode.TRANSIT, r5py.TransportMode.WALK]