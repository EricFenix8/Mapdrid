import pytest

from app.repositories.matrix import MatrixRepository


def test_missing_file_raises_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        MatrixRepository(tmp_path / "no_existe.parquet")
