import { setWorkerUrl } from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'
import { useMemo } from 'react'
import { Layer, Map, Marker, NavigationControl, Source } from 'react-map-gl/maplibre'
import type { Origin, ReachableCell } from '../api/isochrone'
import { BANDS } from '../lib/bands'
import { toHexagons } from '../lib/hexagons'

// MapLibre procesa el mapa en un hilo aparte (worker); Vite necesita que le digamos dónde está
setWorkerUrl(workerUrl)

type Props = {
  origin: Origin | null
  cells: ReachableCell[]
  maxMinutes: number
  onSelectOrigin: (origin: Origin) => void
}

export function IsochroneMap({ origin, cells, maxMinutes, onSelectOrigin }: Props) {
  // Solo se recalcula cuando cambian las celdas, no al mover el mapa o cambiar el tiempo
  const hexagons = useMemo(() => toHexagons(cells), [cells])

  return (
    <Map
      initialViewState={{ longitude: -3.7035, latitude: 40.4169, zoom: 11 }}
      mapStyle="https://tiles.openfreemap.org/styles/positron"
      cursor="crosshair"
      onClick={(event) => onSelectOrigin({ lat: event.lngLat.lat, lon: event.lngLat.lng })}
    >
      <NavigationControl position="top-right" showCompass={false} />

      <Source id="isochrone" type="geojson" data={hexagons}>
        <Layer
          id="isochrone-fill"
          type="fill"
          filter={['<=', ['get', 'minutes'], maxMinutes]}
          paint={{
            'fill-color': [
              'step',
              ['get', 'minutes'],
              BANDS[0].color,
              BANDS[0].max + 1,
              BANDS[1].color,
              BANDS[1].max + 1,
              BANDS[2].color,
              BANDS[2].max + 1,
              BANDS[3].color,
            ],
            'fill-opacity': 0.55,
          }}
        />
      </Source>

      {origin && <Marker longitude={origin.lon} latitude={origin.lat} color="#e6550d" />}
    </Map>
  )
}
