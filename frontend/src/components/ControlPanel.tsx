import { BANDS } from '../lib/bands'

type Props = {
  maxMinutes: number
  onChangeMaxMinutes: (minutes: number) => void
  status: string
}

export function ControlPanel({ maxMinutes, onChangeMaxMinutes, status }: Props) {
  return (
    <section className="panel">
      <h1>Mapdrid</h1>
      <p>¿Hasta dónde llegas en metro y andando?</p>

      <div className="times" role="group" aria-label="Tiempo máximo de viaje">
        {BANDS.map(({ max, color }) => (
          <button
            key={max}
            type="button"
            aria-pressed={max === maxMinutes}
            onClick={() => onChangeMaxMinutes(max)}
          >
            <span className="swatch" style={{ background: color }} />
            {max} min
          </button>
        ))}
      </div>

      <p className="status" role="status">
        {status}
      </p>

      <footer>
        Laborable a las 8:00. Horarios de mayo de 2025, con la línea 3 estimada.{' '}
        <a href="http://www.crtm.es/">Powered by CRTM</a>
      </footer>
    </section>
  )
}
