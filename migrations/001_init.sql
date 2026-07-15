-- ============================================================
-- Idle RPG Bot — initial schema
-- Postgres 15+
-- ============================================================

BEGIN;

-- ============ USERS ============
CREATE TABLE users (
    telegram_id       BIGINT PRIMARY KEY,
    username          VARCHAR(64),
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_seen_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    level             INT         NOT NULL DEFAULT 1,
    xp                BIGINT      NOT NULL DEFAULT 0,
    energy            INT         NOT NULL DEFAULT 100,
    energy_max        INT         NOT NULL DEFAULT 100,
    energy_updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    soft_currency     BIGINT      NOT NULL DEFAULT 0,
    hard_currency     BIGINT      NOT NULL DEFAULT 0,
    vip_tier          SMALLINT    NOT NULL DEFAULT 0,
    banned            BOOLEAN     NOT NULL DEFAULT FALSE
);
CREATE INDEX idx_users_last_seen ON users(last_seen_at) WHERE banned = FALSE;

-- ============ STATIC CATALOG ============
CREATE TABLE creature_types (
    id   SMALLSERIAL PRIMARY KEY,
    name VARCHAR(32) UNIQUE NOT NULL
);

CREATE TABLE type_effectiveness (
    attacker_type SMALLINT REFERENCES creature_types(id),
    defender_type SMALLINT REFERENCES creature_types(id),
    multiplier    NUMERIC(3,2) NOT NULL,
    PRIMARY KEY (attacker_type, defender_type)
);

CREATE TABLE creature_species (
    id              INT PRIMARY KEY,
    name            VARCHAR(64) NOT NULL,
    type_id         SMALLINT REFERENCES creature_types(id),
    rarity          SMALLINT NOT NULL,
    base_hp         INT NOT NULL,
    base_atk        INT NOT NULL,
    base_def        INT NOT NULL,
    base_spd        INT NOT NULL,
    evolves_to      INT REFERENCES creature_species(id),
    evolve_level    SMALLINT,
    catch_base_rate NUMERIC(4,3) NOT NULL
);
CREATE INDEX idx_species_rarity ON creature_species(rarity);

-- ============ OWNERSHIP ============
CREATE TABLE user_creatures (
    id          BIGSERIAL PRIMARY KEY,
    owner_id    BIGINT NOT NULL REFERENCES users(telegram_id) ON DELETE CASCADE,
    species_id  INT    NOT NULL REFERENCES creature_species(id),
    level       SMALLINT NOT NULL DEFAULT 1,
    xp          INT      NOT NULL DEFAULT 0,
    iv_stats    JSONB    NOT NULL,
    nickname    VARCHAR(32),
    is_active   BOOLEAN  NOT NULL DEFAULT FALSE,
    obtained_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_uc_owner_active ON user_creatures(owner_id) WHERE is_active;
CREATE INDEX idx_uc_owner ON user_creatures(owner_id);

CREATE TABLE items (
    id       INT PRIMARY KEY,
    name     VARCHAR(64) NOT NULL,
    category VARCHAR(24) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE user_inventory (
    owner_id BIGINT REFERENCES users(telegram_id) ON DELETE CASCADE,
    item_id  INT    REFERENCES items(id),
    qty      INT    NOT NULL DEFAULT 0,
    PRIMARY KEY (owner_id, item_id)
);

-- ============ IDLE PROGRESS ============
CREATE TABLE idle_progress (
    owner_id      BIGINT PRIMARY KEY REFERENCES users(telegram_id) ON DELETE CASCADE,
    zone_id       INT NOT NULL DEFAULT 1,
    started_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_claim_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    pending_xp    BIGINT NOT NULL DEFAULT 0,
    pending_gold  BIGINT NOT NULL DEFAULT 0,
    pending_drops JSONB  NOT NULL DEFAULT '[]'::jsonb
);

-- ============ AUDIT / ANTIFRAUD ============
CREATE TABLE payments (
    id           BIGSERIAL,
    owner_id     BIGINT REFERENCES users(telegram_id),
    provider     VARCHAR(16) NOT NULL,
    provider_ref VARCHAR(128) NOT NULL,
    amount_minor BIGINT NOT NULL,
    currency     VARCHAR(8)  NOT NULL,
    sku          VARCHAR(64) NOT NULL,
    status       VARCHAR(16) NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (id, created_at),
    UNIQUE (provider, provider_ref, created_at)
) PARTITION BY RANGE (created_at);

CREATE TABLE payments_2026_07 PARTITION OF payments
    FOR VALUES FROM ('2026-07-01') TO ('2026-08-01');
CREATE TABLE payments_2026_08 PARTITION OF payments
    FOR VALUES FROM ('2026-08-01') TO ('2026-09-01');

CREATE TABLE battle_log (
    id       BIGSERIAL,
    owner_id BIGINT NOT NULL,
    ts       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    result   SMALLINT NOT NULL,
    payload  JSONB NOT NULL,
    PRIMARY KEY (id, ts)
) PARTITION BY RANGE (ts);

CREATE TABLE battle_log_2026_07 PARTITION OF battle_log
    FOR VALUES FROM ('2026-07-01') TO ('2026-08-01');
CREATE TABLE battle_log_2026_08 PARTITION OF battle_log
    FOR VALUES FROM ('2026-08-01') TO ('2026-09-01');

COMMIT;
