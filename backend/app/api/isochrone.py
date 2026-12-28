from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_matrix_repository
from app.core.config import Settings, get_settings
from app.repositories.matrix import MatrixRepository
from app.schemas.isochrone import IsochroneResponse
from app.services.isochrone import OriginOutsideGridError, compute_isochrone

router = APIRouter(prefix="/api", tags=["isochrone"])


@router.get("/isochrone", response_model=IsochroneResponse)
def get_isochrone(
    repository: Annotated[MatrixRepository, Depends(get_matrix_repository)],
    settings: Annotated[Settings, Depends(get_settings)],
    lat: Annotated[float, Query(ge=40.30, le=40.65, description="Latitud del origen")],
    lon: Annotated[float, Query(ge=-3.90, le=-3.51, description="Longitud del origen")],
    max_minutes: Annotated[int, Query(ge=1, le=60, description="Tiempo máximo de viaje")] = 30,
) -> IsochroneResponse:
    """Hexágonos alcanzables desde un punto en metro y andando, un laborable a las 8:00."""
    try:
        return compute_isochrone(repository, lat, lon, max_minutes, settings.h3_resolution)
    except OriginOutsideGridError:
        raise HTTPException(status_code=404, detail="El punto está fuera del municipio de Madrid")
