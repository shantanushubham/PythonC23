import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig(({ mode }) => {
  const { LEDGER_API_ORIGIN = 'http://127.0.0.1:8000' } = loadEnv(mode, process.cwd(), '');
  const proxy = { '/api': { target: LEDGER_API_ORIGIN, changeOrigin: true } };
  return {
    plugins: [react()],
    server: { proxy },
    preview: { proxy },
  };
});
