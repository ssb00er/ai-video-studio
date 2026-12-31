INSERT INTO users (email, credits, token_hash)
SELECT 'load' || i || '@example.test', 10,
       encode(sha256(convert_to(:'secret' || '-' || i, 'UTF8')), 'hex')
FROM generate_series(1, 50) AS i
ON CONFLICT (email) DO UPDATE
SET credits = 10, token_hash = EXCLUDED.token_hash;