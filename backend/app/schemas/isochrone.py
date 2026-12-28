"""Forma de los datos que devuelve la API"""

from pydantic import BaseModel


class ReachableCell(BaseModel):
    cell: str
    minutes: int


class IsochroneResponse(BaseModel):
    origin: str
    max_minutes: int
    cells: list[ReachableCell]
