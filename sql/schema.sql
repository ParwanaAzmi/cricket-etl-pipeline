CREATE TABLE IF NOT EXISTS matches (
    match_id        TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    match_type      TEXT NOT NULL,
    status          TEXT,
    venue           TEXT,
    start_time_utc  TIMESTAMP,
    team_1          TEXT,
    team_2          TEXT,
    match_ended     BOOLEAN NOT NULL,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS innings (
    match_id    TEXT NOT NULL REFERENCES matches (match_id),
    inning      TEXT NOT NULL,
    runs        INT,
    wickets     INT,
    overs       NUMERIC(5,1),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (match_id, inning)
);
