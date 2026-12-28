"""Datos de prueba: una matriz diminuta, para no depender de la real (que no está en git)."""

import duckdb
import h3
import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_matrix_repository
from app.main import app
from app.repositories.matrix import MatrixRepository

SOL = (40.4169, -3.7035)


@pytest.fixture
def sol_cell() -> str:
    return h3.latlng_to_cell(*SOL, 9)


@pytest.fixture
def client(tmp_path, sol_cell):
    near, far = sorted(h3.grid_ring(sol_cell, 1))[:2]
    path = tmp_path / "matrix.parquet"
    duckdb.execute(
        f"""
        COPY (
            SELECT * FROM (VALUES ('{sol_cell}', '{sol_cell}', 0),
                                  ('{sol_cell}', '{near}', 5),
                                  ('{sol_cell}', '{far}', 40))
            AS t(origin, destination, minutes)
        ) TO '{path.as_posix()}' (FORMAT parquet)
        """
    )
    app.dependency_overrides[get_matrix_repository] = lambda: MatrixRepository(path)
    yield TestClient(app)
    app.dependency_overrides.clear()
