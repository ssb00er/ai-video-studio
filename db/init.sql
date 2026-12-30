CREATE TABLE users (
    id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email    TEXT NOT NULL UNIQUE,
    credits  INTEGER NOT NULL DEFAULT 0 CHECK (credits >= 0)
);

CREATE TABLE jobs (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id          UUID NOT NULL REFERENCES users(id),
    status           TEXT NOT NULL DEFAULT 'queued'
                     CHECK (status IN ('queued', 'running', 'succeeded', 'failed')),
    idempotency_key  TEXT NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, idempotency_key)
);

CREATE TABLE credit_reservations (
    job_id  UUID PRIMARY KEY REFERENCES jobs(id),
    status  TEXT NOT NULL DEFAULT 'reserved'
            CHECK (status IN ('reserved', 'captured', 'released'))
);

-- for the sweeper that looks for stuck jobs
CREATE INDEX jobs_status_updated_idx ON jobs (status, updated_at);

-- fictional test user
INSERT INTO users (email, credits) VALUES ('johndocker@example.test', 10);