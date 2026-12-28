export type Origin = { lat: number; lon: number }

export type ReachableCell = { cell: string; minutes: number }

export type Isochrone = {
  origin: string
  max_minutes: number
  cells: ReachableCell[]
}

export const MAX_MINUTES = 60

export async function fetchIsochrone(origin: Origin, signal?: AbortSignal): Promise<Isochrone> {
  const params = new URLSearchParams({
    lat: String(origin.lat),
    lon: String(origin.lon),
    max_minutes: String(MAX_MINUTES),
  })
  const response = await fetch(`/api/isochrone?${params}`, { signal })

  if (response.status === 404 || response.status === 422) {
    throw new Error('Ese punto está fuera del municipio de Madrid. Prueba con otro.')
  }
  if (!response.ok) {
    throw new Error('No se ha podido calcular la isócrona. ¿Está arrancado el backend?')
  }
  return response.json()
}
