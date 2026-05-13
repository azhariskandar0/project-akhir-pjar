import sqlite3
import pandas as pd
from datetime import datetime
import os

DB_PATH = "network_history.db"

def init_db():
    """Initializes the SQLite database and creates the necessary table."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metrics (
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            latency REAL,
            download REAL,
            upload REAL,
            signal_dbm INTEGER,
            link_speed_mbps REAL
        )
    ''')
    conn.commit()
    conn.close()

def log_metrics(latency, download=None, upload=None, signal=None, link_speed=None):
    """Inserts a new row of metrics into the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO metrics (latency, download, upload, signal_dbm, link_speed_mbps)
        VALUES (?, ?, ?, ?, ?)
    ''', (latency, download, upload, signal, link_speed))
    
    conn.commit()
    conn.close()

def get_historical_data(days=7):
    """
    Retrieves historical metrics for the past `days` as a Pandas DataFrame.
    """
    if not os.path.exists(DB_PATH):
        return pd.DataFrame()
        
    conn = sqlite3.connect(DB_PATH)
    query = f'''
        SELECT * FROM metrics 
        WHERE timestamp >= datetime('now', '-{days} days')
        ORDER BY timestamp ASC
    '''
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    if not df.empty:
        # Convert timestamp strings to datetime objects
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
    return df
