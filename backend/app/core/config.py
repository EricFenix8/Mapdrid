"""Configuración del backend. Cada valor se puede cambiar con una variable de entorno MAPDRID_*"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MAPDRID_")

    data_dir: Path = ROOT / "data/processed"
    matrix_file: str = "matrix_transit_08.parquet"
    h3_resolution: int = 9

    @property
    def matrix_path(self) -> Path:
        return self.data_dir / self.matrix_file


@lru_cache
def get_settings() -> Settings:
    return Settings()
