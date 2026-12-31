ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'
    CHECK (role IN ('user', 'admin'));
ALTER TABLE users ADD COLUMN token_hash TEXT UNIQUE;
INSERT INTO users (email, credits, role) VALUES
    ('bob@example.test', 10, 'user'), ('admin@example.test', 0, 'admin');