# Architecture

## Overview

```
Telegram ─▶ Nginx/Traefik ─▶ aiogram webhook (N workers)
                                 │
                                 ├─▶ Redis (hot state, streams, pity, leaderboards)
                                 │
                                 ├─▶ PgBouncer ─▶ Postgres 15 (durable)
                                 │
                                 └─▶ Redis Streams event bus
                                        ├─▶ worker-idle-tick
                                        ├─▶ worker-payment-reconciler
                                        └─▶ worker-antifraud
```

## Data model

- `users` — Telegram id keyed, tracks lazy energy (`energy_updated_at`).
- `creature_species` + `type_effectiveness` — immutable catalog, cached in Redis.
- `user_creatures` — owned creatures with IV JSONB; partial index for active team.
- `idle_progress` — pending XP/gold accumulator, materialized on claim.
- `payments`, `battle_log` — partitioned by month, drop old partitions cheaply.

## Scaling rules

1. **Regen and idle are lazy.** No cron writes energy or XP per user. Read-time compute.
2. **Redis is the hot state.** Write-behind to Postgres via streams in batches.
3. **PgBouncer transaction mode.** asyncpg configured with `statement_cache_size=0`.
4. **Partial indexes.** `WHERE is_active`, `WHERE banned = FALSE`.
5. **Partition big tables** by month.
6. **Idempotency.** `payments (provider, provider_ref)` unique + `client_action_id` on battle mutations.

## Monetization

Tiered layering — see README section in bot for the shop.

| Layer            | Product                       | Purpose              |
|------------------|-------------------------------|----------------------|
| Onboarding trap  | Starter Pack $0.99            | 8–15% D1 conversion  |
| Subscriptions    | Battle Pass, Daily Gems       | Retention + FOMO     |
| Consumables      | XP Potions, Lucky Charm       | Frequent purchases   |
| Time skip        | 2h / 8h / 24h                 | Convenience gate     |
| Gacha            | 10x pull with 90-pull pity    | Whale bait           |
| Cosmetics        | Skins, chat emojis            | Status signalling    |
| Whale bundles    | Titan Pack $99                | 5% of users = 60% $  |

## Antifraud

- 24h cap on idle catch-up to prevent clock manipulation.
- Every state-changing action carries a `client_action_id` — dedup at the Redis layer.
- Async worker replays `battle_log` payloads and flags stats outside envelope.
- Publish gacha drop rates (regulatory in BR/EU).
