# Idle RPG Bot

Idle RPG multiplayer bot for Telegram — creature collection, auto-battles, gacha and idle progression.

## Stack

- **Bot**: Python 3.11 + [aiogram 3](https://docs.aiogram.dev/)
- **DB**: PostgreSQL 15 (durable) + Redis 7 (hot state / queues)
- **Broker**: Redis Streams (event bus between handler and workers)
- **Payments**: Telegram Stars (native) + Stripe (fiat) + crypto webhook
- **Infra**: Docker Compose local, Prometheus/Grafana ready

## Quick start (local)

```bash
cp .env.example .env
# edit BOT_TOKEN, DATABASE_URL, REDIS_URL

docker compose up -d postgres redis
psql "$DATABASE_URL" -f migrations/001_init.sql
psql "$DATABASE_URL" -f migrations/002_seed.sql

pip install -r requirements.txt
python -m src.main         # bot
python -m src.workers.idle_tick   # separate process
```

## Project layout

```
migrations/         SQL schema + seed data
src/
  main.py           aiogram dispatcher entrypoint
  config.py         env loader
  db.py             asyncpg pool + PgBouncer friendly
  redis_client.py   redis + streams helpers
  handlers/         Telegram command handlers (/start, /battle, /shop, ...)
  services/         Domain logic: battle, capture, energy, inventory
  workers/          idle_tick, payment_reconciler, catalog_cache
  payments/         Stars invoice + Stripe webhook
tests/              pytest suite
.github/workflows/  CI
```

## Architecture

See [`docs/architecture.md`](docs/architecture.md) — schema rationale,
scaling model, monetization, and antifraud notes.

## License

MIT
