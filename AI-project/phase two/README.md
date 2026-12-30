# Mindlab practice grid

From `phase two` with Docker Compose and a running Linux container engine, run

```sh
docker compose up --build --wait
```

Open http://127.0.0.1:8000 and choose a square. Reload to see the last saved move. A separate browser profile starts with an empty board. The browser keeps an opaque HttpOnly cookie for 30 days. Clearing it loses access to that board. PostgreSQL stores the token hash and latest cell only. There is no automatic row expiration yet.

The defaults require no environment file. To change the port, copy `.env.example` to `.env` and set `PORT`. Uvicorn listens on 0.0.0.0 inside the container. Compose publishes the chosen port on loopback. Use `COOKIE_SECURE=true` behind HTTPS.

Compose starts PostgreSQL with TCP disabled. Only containers sharing its Unix socket have database access. This local setup trusts socket clients with administrator privileges. Keep the socket private. For a separate database supply a restricted `postgresql+psycopg` URL through `DATABASE_URL` to the app container and keep credentials outside Git. Alembic upgrades the schema before Uvicorn starts.

- `GET /health` checks the HTTP process. `GET /ready` checks the board table and returns 503 on database failure.
- `GET /api/board` opens or resumes a session. `PUT /api/move` takes JSON such as `{"cell": 0}` with the same cookie. Cells run from A1 (0) to E5 (24) in row order.

Stop with `docker compose down`. Keep the named volumes to retain moves.

## Regression test

Run `python tests/test_stack.py` with Python 3.12 and Docker Compose. It uses a unique project and local port, checks startup, assets, probes, invalid inputs and two independent cookie jars, then recreates both containers and checks both saved moves. It stops its containers and preserves the test volumes.
