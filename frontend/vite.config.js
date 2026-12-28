import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Tal como o Nginx do ShipFast, o proxy remove o /api antes de chegar ao FastAPI.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { '/api': { target: 'http://127.0.0.1:8000', rewrite: (path) => path.replace(/^\/api/, '') } },
  },
  preview: {
    proxy: { '/api': { target: 'http://127.0.0.1:8000', rewrite: (path) => path.replace(/^\/api/, '') } },
  },
})
