"""Acceso a la matriz de tiempos precalculada por el pipeline."""

from pathlib import Path

import duckdb


class MatrixRepository:
    def __init__(self, path: Path):
        if not path.exists():
            raise FileNotFoundError(f"No existe {path}. Ejecuta antes el pipeline.")
        self._path = str(path)
        self._connection = duckdb.connect()

    def reachable_from(self, origin: str, max_minutes: int) -> list[tuple[str, int]]:
        """Pares (hexágono, minutos) alcanzables desde un origen, del más cercano al más lejano."""
        # Un cursor por consulta, porque las peticiones pueden llegar en paralelo
        cursor = self._connection.cursor()
        return cursor.execute(
            """
            SELECT destination, minutes
            FROM read_parquet(?)
            WHERE origin = ? AND minutes <= ?
            ORDER BY minutes
            """,
            [self._path, origin, max_minutes],
        ).fetchall()
