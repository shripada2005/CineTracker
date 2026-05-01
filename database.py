import os
import psycopg2
from psycopg2.extras import RealDictCursor


def get_db():
    """Return a new PostgreSQL connection.

    - Local development: connects via TCP (host/port).
    - Cloud Run: connects via Cloud SQL Unix socket when CLOUD_SQL_INSTANCE is set.
    """
    cloud_sql_instance = os.environ.get("CLOUD_SQL_INSTANCE")  # e.g. myproject:us-central1:myinstance

    if cloud_sql_instance:
        # Cloud Run → Cloud SQL via Unix socket (no proxy needed)
        conn = psycopg2.connect(
            dbname=os.environ.get("DB_NAME", "movie_tracker"),
            user=os.environ.get("DB_USER", "postgres"),
            password=os.environ.get("DB_PASSWORD", ""),
            host=f"/cloudsql/{cloud_sql_instance}",
            cursor_factory=RealDictCursor,
        )
    else:
        # Local development via TCP
        conn = psycopg2.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            port=os.environ.get("DB_PORT", 5432),
            dbname=os.environ.get("DB_NAME", "movie_tracker"),
            user=os.environ.get("DB_USER", "shripadakumalla"),
            password=os.environ.get("DB_PASSWORD", ""),
            cursor_factory=RealDictCursor,
        )

    conn.autocommit = False
    return conn


def init_db():
    """Run schema.sql and seed.sql to initialise the database (idempotent)."""
    base = os.path.dirname(os.path.abspath(__file__))
    conn = get_db()
    try:
        with conn.cursor() as cur:
            with open(os.path.join(base, "schema.sql"), "r") as f:
                cur.execute(f.read())
            with open(os.path.join(base, "seed.sql"), "r") as f:
                cur.execute(f.read())
        conn.commit()
        print("Database initialised successfully.")
    except Exception as e:
        conn.rollback()
        print(f"Database init error: {e}")
        raise
    finally:
        conn.close()
