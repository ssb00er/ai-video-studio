class NoCredits(Exception):
    pass

def reserve(conn, user_id, key):
    """Return (job_id, is_new). conn is a psycopg 3 connection."""
    with conn.transaction():
        # 1. Claim the key first, so a repeat never touches the balance
        row = conn.execute(
            """INSERT INTO jobs (user_id, idempotency_key)
               VALUES (%s, %s)
               ON CONFLICT (user_id, idempotency_key) DO NOTHING
               RETURNING id""",
            (user_id, key),
        ).fetchone()

        if row is None:  # repeated request
            existing = conn.execute(
                "SELECT id FROM jobs WHERE user_id = %s AND idempotency_key = %s",
                (user_id, key),
            ).fetchone()
            return existing[0], False

        job_id = row[0]

        # 2. Check and spend in one step
        cur = conn.execute(
            "UPDATE users SET credits = credits - 1 WHERE id = %s AND credits >= 1",
            (user_id,),
        )
        if cur.rowcount == 0:
            raise NoCredits()  # rolls back the job too

        # 3. Record the reservation
        conn.execute("INSERT INTO credit_reservations (job_id) VALUES (%s)", (job_id,))
        return job_id, True