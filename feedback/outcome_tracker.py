
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


DB_PATH = Path("database/trustchain.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(DB_PATH)


def initialize_feedback_db():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS decision_outcomes (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            decision_id TEXT UNIQUE,

            predicted_decision TEXT NOT NULL,

            predicted_confidence REAL NOT NULL,

            actual_outcome TEXT NOT NULL,

            is_correct INTEGER NOT NULL,

            error_category TEXT,

            feedback_timestamp TEXT NOT NULL

        )
    """)

    connection.commit()
    connection.close()

    print("Feedback database initialized.")


def record_outcome(
    decision_id,
    predicted_decision,
    predicted_confidence,
    actual_outcome,
    error_category
):

    is_correct = int(
        predicted_decision == actual_outcome
    )

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO decision_outcomes (
            decision_id,
            predicted_decision,
            predicted_confidence,
            actual_outcome,
            is_correct,
            error_category,
            feedback_timestamp
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        decision_id,
        predicted_decision,
        predicted_confidence,
        actual_outcome,
        is_correct,
        error_category,
        datetime.now(timezone.utc).isoformat()
    ))

    connection.commit()
    connection.close()

    print("\nOutcome recorded successfully.")

    return is_correct


def get_feedback_history():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            decision_id,
            predicted_decision,
            predicted_confidence,
            actual_outcome,
            is_correct,
            error_category
        FROM decision_outcomes
        ORDER BY id
    """)

    records = cursor.fetchall()

    connection.close()

    return records
