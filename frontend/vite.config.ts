import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // En desarrollo, las llamadas a /api se reenvían al backend de FastAPI
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
