import sqlite3
import threading
from datetime import datetime

# Thread lock for concurrent access from Flask + agent
_lock = threading.Lock()

# Create connection
conn = sqlite3.connect(
    "interview.db",
    check_same_thread=False
)

cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS interview_logs(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    interview_id INTEGER,

    question TEXT,

    answer TEXT,

    score INTEGER,

    weakness TEXT,

    followup TEXT,
               
    skill TEXT,

    created_at TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS interviews(

    interview_id INTEGER PRIMARY KEY AUTOINCREMENT,

    resume_name TEXT,

    started_at TEXT,

    ended_at TEXT,

    duration INTEGER,

    average_score REAL,

    total_questions INTEGER,

    total_followups INTEGER,

    ended_early INTEGER
)
""")

conn.commit()


def save_log(
        interview_id,
        question,
        answer,
        score,
        weakness,
        followup,
        skill,):

    with _lock:

        cursor.execute(
            """
            INSERT INTO interview_logs(
                interview_id,
                question,
                answer,
                score,
                weakness,
                followup,
                skill,
                created_at
            )
            VALUES(?,?,?,?,?,?,?,?)
            """,
            (
                interview_id,
                question,
                answer,
                score,
                weakness,
                followup,
                skill,
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            )
        )

        conn.commit()

def start_interview(
        interview_id,
        resume_name):

    with _lock:

        cursor.execute(
            """
            INSERT INTO interviews(

                interview_id,

                resume_name,

                started_at

            )

            VALUES(?,?,?)
            """,
            (
                interview_id,
                resume_name,
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            )
        )

        conn.commit()

def finish_interview(

        interview_id,

        average_score,

        total_questions,

        total_followups,

        ended_early

):

    with _lock:

        cursor.execute(
            """
            SELECT started_at

            FROM interviews

            WHERE interview_id=?
            """,
            (interview_id,)
        )

        row = cursor.fetchone()

        if row:

            started = datetime.strptime(
                row[0],
                "%Y-%m-%d %H:%M:%S"
            )

            ended = datetime.now()

            duration = int(
                (ended - started)
                .total_seconds()
            )

        else:

            ended = datetime.now()

            duration = 0

        cursor.execute(
            """
            UPDATE interviews

            SET

            ended_at=?,

            duration=?,

            average_score=?,

            total_questions=?,

            total_followups=?,

            ended_early=?

            WHERE interview_id=?
            """,
            (

                ended.strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),

                duration,

                average_score,

                total_questions,

                total_followups,

                int(ended_early),

                interview_id
            )
        )

        conn.commit()


def get_all_logs():

    with _lock:

        cursor.execute("""
        SELECT *
        FROM interview_logs
        ORDER BY id ASC
        """)

        return cursor.fetchall()


def get_log_by_id(log_id):

    with _lock:

        cursor.execute(
            """
            SELECT *
            FROM interview_logs
            WHERE id = ?
            """,
            (log_id,)
        )

        return cursor.fetchone()


def get_logs_by_interview_id(interview_id):

    with _lock:

        cursor.execute(
            """
            SELECT *
            FROM interview_logs
            WHERE interview_id = ?
            ORDER BY id ASC
            """,
            (interview_id,)
        )

        return cursor.fetchall()


def get_latest_interview_id():

    with _lock:

        cursor.execute("""
        SELECT MAX(interview_id)
        FROM interview_logs
        """)

        result = cursor.fetchone()[0]

        return result


def get_next_interview_id():

    with _lock:

        cursor.execute("""
        SELECT MAX(interview_id)
        FROM interviews
        """)

        result = cursor.fetchone()[0]

        if result is None:

            return 1

        return result + 1
    
def get_interview(interview_id):

    with _lock:

        cursor.execute(
            """
            SELECT *

            FROM interviews

            WHERE interview_id=?
            """,
            (interview_id,)
        )

        return cursor.fetchone()
    
def get_all_interviews():

    with _lock:

        cursor.execute("""
        SELECT *

        FROM interviews

        ORDER BY interview_id DESC
        """)

        return cursor.fetchall()


def clear_interviews():

    with _lock:

        cursor.execute("""
        DELETE FROM interviews
        """)

        conn.commit()

def delete_log(log_id):

    with _lock:

        cursor.execute(
            """
            DELETE FROM interview_logs
            WHERE id = ?
            """,
            (log_id,)
        )

        conn.commit()


def clear_logs():

    with _lock:

        cursor.execute("""
        DELETE FROM interview_logs
        """)

        conn.commit()


def close_db():

    conn.close()
