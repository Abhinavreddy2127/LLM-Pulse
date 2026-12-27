import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv(override=True)

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD") or None,
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME", "llm_pulse")
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# TEST DATABASE CONNECTION

def test_connection():

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database()")
        )

        print("Database connected successfully!")
        print("Database:", result.scalar())


# INSERT LLM REQUEST

def save_llm_log(record):

    query = text("""
        INSERT INTO llm_logs (
            request_id,
            timestamp,
            model,
            input_tokens,
            output_tokens,
            total_tokens,
            latency,
            status,
            cost,
            error
        )
        VALUES (
            :request_id,
            :timestamp,
            :model,
            :input_tokens,
            :output_tokens,
            :total_tokens,
            :latency,
            :status,
            :cost,
            :error
        )
        ON CONFLICT (request_id) DO NOTHING
    """)

    with engine.begin() as connection:
        connection.execute(query, record)


# INSERT IMAGE GENERATION REQUEST

def save_image_log(record):

    query = text("""
        INSERT INTO image_logs (
            request_id,
            timestamp,
            model,
            images_generated,
            latency,
            status,
            error
        )
        VALUES (
            :request_id,
            :timestamp,
            :model,
            :images_generated,
            :latency,
            :status,
            :error
        )
        ON CONFLICT (request_id) DO NOTHING
    """)

    with engine.begin() as connection:
        connection.execute(query, record)


# FETCH LLM LOGS

def fetch_llm_logs():

    return pd.read_sql(
        "SELECT * FROM llm_logs ORDER BY timestamp DESC",
        engine
    )


# FETCH IMAGE LOGS

def fetch_image_logs():

    return pd.read_sql(
        "SELECT * FROM image_logs ORDER BY timestamp DESC",
        engine
    )


if __name__ == "__main__":

    test_connection()
def save_alert(record):

    query = text("""
        INSERT INTO alert_history (
            alert_id,
            timestamp,
            severity,
            type,
            message
        )
        VALUES (
            :alert_id,
            :timestamp,
            :severity,
            :type,
            :message
        )
        ON CONFLICT (alert_id) DO NOTHING
    """)

    with engine.begin() as connection:
        connection.execute(query, record)


def fetch_alerts():

    return pd.read_sql(
        """
        SELECT * FROM alert_history
        ORDER BY timestamp DESC
        """,
        engine
    )