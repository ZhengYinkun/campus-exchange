/// <reference types="vitest" />
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  base: '/campus-exchange/',
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
  test: {
    environment: 'jsdom',
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json-summary', 'html'],
      include: ['src/**/*.{ts,vue,tsx}'],
      exclude: [
        'src/main.ts',
        'src/**/*.d.ts',
        'src/types.ts',
        'src/router/index.ts',
        'src/**/*.spec.ts',
        'src/**/*.spec.tsx',
      ],
    },
  },
})
