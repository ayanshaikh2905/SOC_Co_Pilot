import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/incidents': 'http://127.0.0.1:8000',
      '/alerts': 'http://127.0.0.1:8000',
      '/notifications': 'http://127.0.0.1:8000',
      '/stats': 'http://127.0.0.1:8000',
      '/health': 'http://127.0.0.1:8000',
      '/auth': 'http://127.0.0.1:8000',
      '/agents': 'http://127.0.0.1:8000',
      '/explain': 'http://127.0.0.1:8000',
      '/soar': 'http://127.0.0.1:8000',
      '/simulator': 'http://127.0.0.1:8000',
      '/threat-intel': 'http://127.0.0.1:8000',
      '/ws': {
        target: 'ws://127.0.0.1:8000',
        ws: true,
      },
    },
  },
})
