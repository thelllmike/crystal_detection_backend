"""
Run all pending SQL migrations in the migrations/ folder.

Usage:
    python migrate.py
"""
import glob
import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()


def run_migrations() -> None:
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL must be set in .env")

    conn = psycopg2.connect(db_url)
    conn.autocommit = True
    cur = conn.cursor()

    # Ensure migration tracking table exists
    cur.execute("""
        create table if not exists _migrations (
            id          serial      primary key,
            filename    text        unique not null,
            applied_at  timestamptz not null default now()
        )
    """)

    # Fetch already-applied migrations
    cur.execute("select filename from _migrations")
    applied = {row[0] for row in cur.fetchall()}

    # Run pending migrations in order
    migration_files = sorted(glob.glob("migrations/*.sql"))
    if not migration_files:
        print("No migration files found in migrations/")
        return

    pending = [f for f in migration_files if os.path.basename(f) not in applied]
    if not pending:
        print("All migrations already applied.")
        return

    for filepath in pending:
        filename = os.path.basename(filepath)
        print(f"Applying {filename} ...", end=" ")
        with open(filepath) as f:
            cur.execute(f.read())
        cur.execute("insert into _migrations (filename) values (%s)", (filename,))
        print("done.")

    cur.close()
    conn.close()
    print(f"\n{len(pending)} migration(s) applied successfully.")


if __name__ == "__main__":
    run_migrations()
