import sqlite3
import pandas as pd

conn = sqlite3.connect("interview.db")

df = pd.read_sql_query(
    "SELECT * FROM interviews",
    conn
)

print(df)

conn.close()