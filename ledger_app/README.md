# Ledger

Ledger has a Django REST backend (`django_backend/`) and a React frontend
(`web_frontend/`). You’ll need Docker, `uv`, and Node.js 20.19+ or 22.12+.

## Run locally

From `ledger_app/`, start the database and backend in one terminal:

```sh
cd django_backend
docker compose up -d --wait db
uv sync --locked
uv run python manage.py migrate
uv run python manage.py runserver 127.0.0.1:8000
```

In another terminal:

```sh
cd web_frontend
npm ci
npm run dev
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173) and create an account. Ledger
creates a zero-balance wallet automatically. To try the full flow, link a test
bank account, add money, then send some to a second user's wallet ID. Use a
separate browser window or profile to sign in as the recipient. **Bank movements
are recorded only in this app; no external bank or payment service is contacted.**

## Verify

```sh
# In web_frontend/
npm test
npx playwright install chromium
npm run test:e2e
npm run build

# In django_backend/ (requires the PostgreSQL service above)
uv run python manage.py test
```

The browser suite builds the frontend and starts Vite preview and the real
Django app on ports 5175 and 8800, with a temporary SQLite database. It does
not write test records to the development database.

Vite proxies `/api/` to Django at `http://127.0.0.1:8000`. Set
`LEDGER_API_ORIGIN` in `web_frontend/.env.local` to use a different backend
origin. For a deployed build, serve `web_frontend/dist/` and route `/api/` to
Django on the same origin. The Vite proxy is only for local development and
preview.
