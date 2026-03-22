import mysql.connector
import sqlite3
import os

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "198.23.53.110"),
    "user": os.environ.get("DB_USER", "uaconline_dba1"),
    "password": os.environ.get("DB_PASS", "6Z0FiJu2n#"),
    "database": os.environ.get("DB_NAME", "uaconline_dba1"),
    "connection_timeout": 5
}

LOCAL_DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'uac_veille_local.db')

def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        print("Connecté à la base de données MySQL (UAC Online).")
        return conn, "mysql"
    except Exception as e:
        print(f"Connexion MySQL impossible : {e}. Basculement sur SQLite locale.")
        os.makedirs(os.path.dirname(LOCAL_DB_PATH), exist_ok=True)
        conn = sqlite3.connect(LOCAL_DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn, "sqlite"

def init_local_db():
    if not os.path.exists(LOCAL_DB_PATH):
        conn = sqlite3.connect(LOCAL_DB_PATH)
        sql_file = os.path.join(os.path.dirname(__file__), 'init_db.sql')
        if os.path.exists(sql_file):
            with open(sql_file, 'r') as f:
                sql_script = f.read()
            conn.executescript(sql_script)
            conn.commit()
            print("Base de données SQLite locale initialisée avec succès.")
        conn.close()

if __name__ == "__main__":
    init_local_db()
