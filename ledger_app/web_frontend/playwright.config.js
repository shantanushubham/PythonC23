import { defineConfig, devices } from '@playwright/test';

const backend = 'http://127.0.0.1:8800';
const frontend = 'http://127.0.0.1:5175';

export default defineConfig({
  testDir: './e2e',
  use: { ...devices['Desktop Chrome'], baseURL: frontend, trace: 'retain-on-failure' },
  webServer: [
    { command: 'uv run --locked python ../web_frontend/e2e/backend.py', cwd: '../django_backend',
      env: { PYTHONDONTWRITEBYTECODE: '1' }, url: `${backend}/api/wallets/me/` },
    {
      command: 'npm run build -- --outDir node_modules/.cache/ledger-e2e && npm run preview -- --outDir node_modules/.cache/ledger-e2e --port 5175 --strictPort',
      env: { LEDGER_API_ORIGIN: backend },
      url: frontend,
    },
  ],
});
