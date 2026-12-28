"""Objetos que FastAPI inyecta en los endpoints."""

from functools import lru_cache

from app.core.config import get_settings
from app.repositories.matrix import MatrixRepository


@lru_cache
def get_matrix_repository() -> MatrixRepository:
    return MatrixRepository(get_settings().matrix_path)
