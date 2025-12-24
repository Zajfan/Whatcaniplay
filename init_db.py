import sqlite3

def create_database(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            min_requirements TEXT,
            recommended_requirements TEXT,
            min_cpu_score INTEGER,
            min_gpu_score INTEGER,
            min_ram INTEGER,
            min_storage INTEGER,
            source TEXT,
            steam_url TEXT,
            gog_url TEXT,
            epic_url TEXT,
            youtube_trailer TEXT
        )
    ''')
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_database("games.db")
    print("games.db initialized.")
