import sqlite3

def migrate_games_table(db_path="games.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    # Add new columns if they don't exist
    columns = [
        ("steam_url", "TEXT"),
        ("epic_url", "TEXT"),
        ("gog_url", "TEXT"),
        ("youtube_trailer", "TEXT")
    ]
    for col, coltype in columns:
        try:
            cursor.execute(f"ALTER TABLE games ADD COLUMN {col} {coltype}")
            print(f"Added column: {col}")
        except sqlite3.OperationalError as e:
            if f"duplicate column name: {col}" in str(e) or "already exists" in str(e):
                print(f"Column already exists: {col}")
            else:
                print(f"Error adding column {col}: {e}")
    conn.commit()
    conn.close()
    print("Migration complete.")

if __name__ == "__main__":
    migrate_games_table()
