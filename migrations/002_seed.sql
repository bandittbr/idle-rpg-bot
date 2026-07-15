-- Seed catalog for local dev
BEGIN;

INSERT INTO creature_types (id, name) VALUES
    (1, 'Fire'), (2, 'Water'), (3, 'Grass'),
    (4, 'Electric'), (5, 'Dark'), (6, 'Light')
ON CONFLICT DO NOTHING;

-- Type chart (attacker -> defender)
INSERT INTO type_effectiveness VALUES
    (1, 3, 2.00), (1, 2, 0.50),
    (2, 1, 2.00), (2, 3, 0.50),
    (3, 2, 2.00), (3, 1, 0.50),
    (4, 2, 2.00), (4, 3, 0.50),
    (5, 6, 2.00), (5, 5, 0.50),
    (6, 5, 2.00), (6, 6, 0.50)
ON CONFLICT DO NOTHING;

INSERT INTO creature_species
    (id, name, type_id, rarity, base_hp, base_atk, base_def, base_spd, catch_base_rate) VALUES
    (1001, 'Emberpup',   1, 1, 40, 12, 10,  8, 0.400),
    (1002, 'Aquafin',    2, 1, 44, 10, 11,  9, 0.400),
    (1003, 'Leafcub',    3, 1, 42, 11, 12,  7, 0.400),
    (2001, 'Boltling',   4, 2, 48, 15, 10, 14, 0.220),
    (2002, 'Shadelet',   5, 2, 46, 16,  9, 13, 0.220),
    (3001, 'Solarion',   6, 4, 70, 24, 18, 16, 0.070),
    (3002, 'Voidmaw',    5, 4, 72, 26, 15, 17, 0.070),
    (4001, 'Pyrelord',   1, 5, 95, 32, 22, 20, 0.020)
ON CONFLICT DO NOTHING;

INSERT INTO items (id, name, category, metadata) VALUES
    (1, 'Basic Ball',     'consumable', '{"ball_bonus":1.0}'),
    (2, 'Great Ball',     'consumable', '{"ball_bonus":1.5}'),
    (3, 'Ultra Ball',     'consumable', '{"ball_bonus":2.5}'),
    (10, 'XP Potion 1h',  'boost',      '{"xp_mult":2.0,"seconds":3600}'),
    (11, 'Lucky Charm',   'boost',      '{"luck":1.5,"seconds":1800}'),
    (20, 'Time Skip 2h',  'consumable', '{"skip_seconds":7200}'),
    (30, 'Skin Pyrelord Neon', 'cosmetic', '{}')
ON CONFLICT DO NOTHING;

COMMIT;
