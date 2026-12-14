#Limpiar el gtfs para que r5py pueda leerlo
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW_GTFS = ROOT / "data/raw/gtfs/google_transit_M4.zip"
CLEAN_GTFS = ROOT / "data/processed/gtfs/metro.zip" 

#Indica si un fichero del GTFS tiene datos además de la cabecera
def has_rows(content: bytes) -> bool:
    lines = [line for line in content.splitlines() if line.strip()]
    return len(lines) > 1

#Copia el GTFS sin las tablas vacías y devuelve las que ha descartado
def remove_empty_tables(source: Path, target: Path) -> list[str]:
    """Copia el GTFS sin las tablas vacías y devuelve las que ha descartado."""
    target.parent.mkdir(parents=True, exist_ok=True)
    removed = []
    with zipfile.ZipFile(source) as zin, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zout:
        for name in zin.namelist():
            content = zin.read(name)
            if has_rows(content):
                zout.writestr(name, content)
            else:
                removed.append(name)
    return removed


if __name__ == "__main__":
    removed = remove_empty_tables(RAW_GTFS, CLEAN_GTFS)
    print(f"GTFS limpio en {CLEAN_GTFS}")
    print(f"Tablas vacías descartadas: {removed}")