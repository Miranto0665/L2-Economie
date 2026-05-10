import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'data.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    # Table utilisateurs
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT UNIQUE NOT NULL,
            full_name   TEXT NOT NULL,
            birth_date  TEXT NOT NULL,
            password    TEXT NOT NULL,
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_active   INTEGER DEFAULT 1
        )
    ''')

    # Table fichiers / dossiers
    c.execute('''
        CREATE TABLE IF NOT EXISTS files (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT NOT NULL,
            description  TEXT,
            category     TEXT DEFAULT 'Général',
            file_type    TEXT NOT NULL,
            file_size    TEXT,
            filename     TEXT NOT NULL,
            original_name TEXT NOT NULL,
            downloads    INTEGER DEFAULT 0,
            uploaded_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Table téléchargements log
    c.execute('''
        CREATE TABLE IF NOT EXISTS download_logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id     INTEGER,
            user_id     INTEGER,
            downloaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(file_id) REFERENCES files(id),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')

    conn.commit()
    conn.close()
    print("[DB] Base de données initialisée.")

if __name__ == '__main__':
    init_db()
