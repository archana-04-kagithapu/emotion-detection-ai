import sqlite3
import hashlib
from datetime import datetime

DB_PATH = "data/app.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Create Users Table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT
                )''')
    
    # Create Analysis Results Table
    c.execute('''CREATE TABLE IF NOT EXISTS analysis_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    input_type TEXT,
                    input_summary TEXT, 
                    prediction_summary TEXT,
                    raw_details TEXT,
                    created_at TEXT,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )''')
    
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    pwd_hash = hash_password(password)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        c.execute("INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)", 
                  (username, pwd_hash, timestamp))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def verify_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    pwd_hash = hash_password(password)
    
    c.execute("SELECT id, username FROM users WHERE username = ? AND password_hash = ?", (username, pwd_hash))
    user = c.fetchone()
    conn.close()
    return user # Returns (id, username) or None

def save_analysis(user_id, input_type, input_summary, prediction_summary, raw_details):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    c.execute('''INSERT INTO analysis_results 
                 (user_id, input_type, input_summary, prediction_summary, raw_details, created_at) 
                 VALUES (?, ?, ?, ?, ?, ?)''', 
              (user_id, input_type, input_summary, prediction_summary, raw_details, timestamp))
    conn.commit()
    conn.close()

def get_user_history(user_id):
    conn = sqlite3.connect(DB_PATH)
    try:
        # Use pandas for easier usage in Streamlit
        import pandas as pd
        df = pd.read_sql_query("SELECT * FROM analysis_results WHERE user_id = ? ORDER BY created_at DESC", 
                               conn, params=(user_id,))
        return df
    except Exception as e:
        return None
    finally:
        conn.close()
