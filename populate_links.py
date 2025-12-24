import requests
import sqlite3
import time
import os
from dotenv import load_dotenv

load_dotenv()

STEAM_SEARCH_URL = "https://store.steampowered.com/api/storesearch/"
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"

# Get API key from environment variable
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# Helper to fetch Steam game info
def fetch_steam_game(name):
    params = {
        "term": name,
        "l": "english",
        "cc": "us"
    }
    resp = requests.get(STEAM_SEARCH_URL, params=params)
    if resp.status_code == 200:
        data = resp.json()
        if data.get("total"):
            game = data["items"][0]
            return {
                "steam_url": f"https://store.steampowered.com/app/{game['id']}/",
                "name": game["name"]
            }
    return None

# Helper to fetch YouTube trailer
def fetch_youtube_trailer(game_name):
    if not YOUTUBE_API_KEY:
        print(f"Warning: No YouTube API key found. Skipping trailer for {game_name}")
        return None
    
    params = {
        "part": "snippet",
        "q": f"{game_name} trailer",
        "type": "video",
        "maxResults": 1,
        "key": YOUTUBE_API_KEY
    }
    resp = requests.get(YOUTUBE_SEARCH_URL, params=params)
    if resp.status_code == 200:
        items = resp.json().get("items", [])
        if items:
            video_id = items[0]["id"]["videoId"]
            return f"https://www.youtube.com/watch?v={video_id}"
    return None

# Populate database with dynamic links
# Usage: python populate_links.py

def populate_links(db_path, game_names):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    for name in game_names:
        steam_info = fetch_steam_game(name)
        youtube_url = fetch_youtube_trailer(name)
        steam_url = steam_info["steam_url"] if steam_info else None
        # Update the database
        cursor.execute("""
            UPDATE games SET steam_url=?, youtube_trailer=? WHERE name=?
        """, (steam_url, youtube_url, name))
        print(f"Updated: {name} | Steam: {steam_url} | YouTube: {youtube_url}")
        time.sleep(1)  # Avoid rate limits
    conn.commit()
    conn.close()

if __name__ == "__main__":
    # Example usage: fetch all games from the database and update their links
    db_path = "games.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM games")
    game_names = [row[0] for row in cursor.fetchall()]
    conn.close()
    populate_links(db_path, game_names)
