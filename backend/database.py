import sqlite3
from datetime import datetime

DB_PATH = 'backend/health_data.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS heart_rate_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            bpm INTEGER NOT NULL,
            classification TEXT NOT NULL,
            stress_level TEXT NOT NULL,
            cardiac_workload TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


def log_data(bpm, classification, stress_level, cardiac_workload):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO heart_rate_logs (timestamp, bpm, classification, stress_level, cardiac_workload)
        VALUES (?, ?, ?, ?, ?)
    ''', (datetime.now().isoformat(), bpm, classification, stress_level, cardiac_workload))
    conn.commit()
    conn.close()


def fetch_recent_data(days: int = 7) -> list:
    """
    Fetch recent heart rate data from the database

    Args:
        days: Number of days to look back

    Returns:
        List of dictionaries containing heart rate data
    """
    from datetime import datetime, timedelta

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Calculate cutoff date
    cutoff_date = datetime.now() - timedelta(days=days)

    # Query recent data
    c.execute('''
        SELECT timestamp, bpm, classification, stress_level, cardiac_workload
        FROM heart_rate_logs
        WHERE timestamp >= ?
        ORDER BY timestamp DESC
    ''', (cutoff_date.isoformat(),))

    rows = c.fetchall()
    conn.close()

    # Convert to list of dictionaries
    data = []
    for row in rows:
        data.append({
            'timestamp': row[0],
            'bpm': row[1],
            'classification': row[2],
            'stress_level': row[3],
            'cardiac_workload': row[4]
        })

    return data

