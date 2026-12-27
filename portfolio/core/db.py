
from collections.abc import Generator

from fastapi import Request
from psycopg import Connection
from psycopg_pool import ConnectionPool


# Create the database connection pool.
def create_connection_pool(database_url: str) -> ConnectionPool:

    pool = ConnectionPool(
        conninfo=database_url,
        min_size=1,
        max_size=10,
        timeout=10,
        kwargs={"connect_timeout": 5},
        open= False
    )

    return pool


# Provide a database connection to FastAPI endpoints.
def get_connection(request: Request) -> Generator[Connection, None, None]:

    pool = request.app.state.db_pool

    with pool.connection() as connection:
        yield connection


# Check whether the database connection is working.
def check_database_connection(pool: ConnectionPool) -> bool:

    with pool.connection(timeout=5) as connection:
        connection.execute("SELECT 1").fetchone()

    return True
