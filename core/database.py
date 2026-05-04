import os
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


load_dotenv()


def get_database_url() -> str:
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError(
            "DATABASE_URL não encontrada no .env. "
            "Configure DATABASE_URL=postgresql+psycopg2://user:password@host:5432/database"
        )

    return database_url


def get_engine() -> Engine:
    database_url = get_database_url()

    return create_engine(
        database_url,
        pool_pre_ping=True,
        future=True,
    )


engine = get_engine()


def run_query(sql: str, params: dict[str, Any] | None = None) -> pd.DataFrame:
    """
    Executes a controlled SQL query and returns a pandas DataFrame.
    """
    with engine.connect() as conn:
        result = conn.execute(
            text(sql),
            params or {},
        )

        rows = result.mappings().all()

    return pd.DataFrame(rows)


def check_database_connection() -> bool:
    """
    Validates PostgreSQL connection.
    """
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))

    return True