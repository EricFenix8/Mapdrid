import type { Feature, FeatureCollection, Polygon } from 'geojson'
import { cellArea, cellToBoundary, UNITS } from 'h3-js'
import type { ReachableCell } from '../api/isochrone'

type HexagonProperties = { minutes: number }

// Convierte los identificadores H3 en polígonos que el mapa puede dibujar
export function toHexagons(cells: ReachableCell[]): FeatureCollection<Polygon, HexagonProperties> {
  return {
    type: 'FeatureCollection',
    features: cells.map(
      ({ cell, minutes }): Feature<Polygon, HexagonProperties> => ({
        type: 'Feature',
        properties: { minutes },
        // true = formato GeoJSON: [lon, lat] y polígono cerrado
        geometry: { type: 'Polygon', coordinates: [cellToBoundary(cell, true)] },
      }),
    ),
  }
}

export function totalAreaKm2(cells: ReachableCell[]): number {
  return cells.reduce((total, { cell }) => total + cellArea(cell, UNITS.km2), 0)
}
