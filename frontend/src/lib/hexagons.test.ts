import { expect, test } from 'vitest'
import { toHexagons, totalAreaKm2 } from './hexagons'

test('convierte una celda H3 en un hexágono cerrado en Madrid', () => {
  const { features } = toHexagons([{ cell: '89390cb1b0bffff', minutes: 12 }])

  expect(features).toHaveLength(1)
  expect(features[0].properties.minutes).toBe(12)

  const ring = features[0].geometry.coordinates[0]
  expect(ring).toHaveLength(7) // 6 vértices + el primero repetido para cerrar
  expect(ring[0]).toEqual(ring[6])

  const [lon, lat] = ring[0]
  expect(lon).toBeCloseTo(-3.7, 1)
  expect(lat).toBeCloseTo(40.4, 1)
})

test('suma el área de las celdas en km²', () => {
  const cell = { cell: '89390cb1b0bffff', minutes: 0 }
  expect(totalAreaKm2([])).toBe(0)
  expect(totalAreaKm2([cell, cell])).toBeCloseTo(0.21, 1)
})
