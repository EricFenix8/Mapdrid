"""Lógica de las isócronas: no sabe nada de HTTP ni de cómo se guardan los datos."""

import h3

from app.repositories.matrix import MatrixRepository
from app.schemas.isochrone import IsochroneResponse, ReachableCell


class OriginOutsideGridError(Exception):
    """El punto de origen no pertenece a la rejilla de Madrid."""


def compute_isochrone(
    repository: MatrixRepository, lat: float, lon: float, max_minutes: int, resolution: int
) -> IsochroneResponse:
    origin = h3.latlng_to_cell(lat, lon, resolution)
    rows = repository.reachable_from(origin, max_minutes)
    if not rows:  # todo origen de la rejilla se alcanza a sí mismo en 0 minutos
        raise OriginOutsideGridError(origin)
    return IsochroneResponse(
        origin=origin,
        max_minutes=max_minutes,
        cells=[ReachableCell(cell=cell, minutes=minutes) for cell, minutes in rows],
    )
