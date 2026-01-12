import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // Development server configuration
    port: 5173,
    strictPort: false,
    
    // Proxy API calls to backend
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        rewrite: (path) => path // Keep /api prefix for routing
      }
    }
  },
  
  build: {
    // Production build configuration
    outDir: 'dist',
    sourcemap: false,
    minify: 'terser'
  },
  
  define: {
    // Define environment variables
    'import.meta.env.VITE_API_URL': JSON.stringify(
      process.env.VITE_API_URL || 'http://localhost:5000/api'
    )
  }
})
