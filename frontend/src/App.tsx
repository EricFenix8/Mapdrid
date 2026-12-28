import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { fetchIsochrone, type Origin, type ReachableCell } from './api/isochrone'
import { ControlPanel } from './components/ControlPanel'
import { IsochroneMap } from './components/IsochroneMap'
import { totalAreaKm2 } from './lib/hexagons'

const NO_CELLS: ReachableCell[] = []

export default function App() {
  const [origin, setOrigin] = useState<Origin | null>(null)
  const [maxMinutes, setMaxMinutes] = useState(30)

  const { data, error, isFetching } = useQuery({
    queryKey: ['isochrone', origin],
    queryFn: ({ signal }) => fetchIsochrone(origin!, signal),
    enabled: origin !== null,
  })

  const cells = data?.cells ?? NO_CELLS

  function getStatus(): string {
    if (!origin) return 'Haz clic en el mapa para elegir un punto de partida.'
    if (isFetching) return 'Calculando…'
    if (error) return error.message
    const reachable = cells.filter((cell) => cell.minutes <= maxMinutes)
    return `Alcanzas ${Math.round(totalAreaKm2(reachable))} km² de Madrid en ${maxMinutes} minutos.`
  }

  return (
    <main>
      <IsochroneMap
        origin={origin}
        cells={cells}
        maxMinutes={maxMinutes}
        onSelectOrigin={setOrigin}
      />
      <ControlPanel
        maxMinutes={maxMinutes}
        onChangeMaxMinutes={setMaxMinutes}
        status={getStatus()}
      />
    </main>
  )
}
