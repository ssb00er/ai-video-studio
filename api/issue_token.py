import hashlib, secrets, sys
from main import db

token = secrets.token_urlsafe(32)
with db() as conn:
    cur = conn.execute("UPDATE users SET token_hash = %s WHERE email = %s",
                       (hashlib.sha256(token.encode()).hexdigest(), sys.argv[1]))
print(token if cur.rowcount else "No such user")