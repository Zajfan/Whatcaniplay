import sqlite3
import requests
import time
import os
import re
from urllib.parse import quote, urljoin

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

def search_steam_game(game_name):
    """Search for game on Steam using their search API"""
    try:
        # Steam search API
        params = {
            'term': game_name,
            'l': 'english',
            'cc': 'us'
        }
        response = requests.get('https://store.steampowered.com/api/storesearch/', params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('total', 0) > 0 and 'items' in data:
                # Get the first (most relevant) result
                game = data['items'][0]
                app_id = game['id']
                return f"https://store.steampowered.com/app/{app_id}/"
    except Exception as e:
        print(f"Error searching Steam for {game_name}: {e}")
    return None

def search_epic_game(game_name):
    """Search for game on Epic Games Store with improved detection"""
    
    # Expanded Epic Games mapping with common games
    epic_games_map = {
        'apex legends': 'apex-legends',
        'fortnite': 'fortnite',
        'rocket league': 'rocket-league', 
        'fall guys': 'fall-guys',
        'grand theft auto v': 'grand-theft-auto-v',
        'gta v': 'grand-theft-auto-v',
        'gta 5': 'grand-theft-auto-v',
        'control': 'control',
        'borderlands 3': 'borderlands-3',
        'metro exodus': 'metro-exodus',
        'hitman 3': 'hitman-3',
        'assassins creed valhalla': 'assassins-creed-valhalla',
        "assassin's creed valhalla": 'assassins-creed-valhalla',
        'cyberpunk 2077': 'cyberpunk-2077',
        'the witcher 3': 'the-witcher-3-wild-hunt-complete-edition',
        'witcher 3': 'the-witcher-3-wild-hunt-complete-edition',
        'red dead redemption 2': 'red-dead-redemption-2',
        'rdr2': 'red-dead-redemption-2',
        'among us': 'among-us',
        'genshin impact': 'genshin-impact',
        'subnautica': 'subnautica',
        'cities skylines': 'cities-skylines',
        'world war z': 'world-war-z',
        'alan wake 2': 'alan-wake-2',
        'dead by daylight': 'dead-by-daylight',
        'tony hawk': 'tony-hawks-pro-skater-1-2',
        'tony hawks pro skater': 'tony-hawks-pro-skater-1-2',
        'minecraft': 'minecraft',
        'batman arkham': 'batman-arkham-trilogy',
        'mass effect legendary edition': 'mass-effect-legendary-edition',
        'battlefield': 'battlefield-2042',
        'far cry 6': 'far-cry-6',
        'watch dogs': 'watch-dogs-2',
        'assassins creed odyssey': 'assassins-creed-odyssey'
    }
    
    game_lower = game_name.lower().strip()
    
    # Direct match
    if game_lower in epic_games_map:
        slug = epic_games_map[game_lower]
        return f"https://store.epicgames.com/en-US/p/{slug}"
    
    # Partial match
    for key, slug in epic_games_map.items():
        if key in game_lower or game_lower in key:
            # Additional verification for partial matches
            key_words = set(key.split())
            game_words = set(game_lower.split())
            if len(key_words.intersection(game_words)) >= len(key_words) * 0.7:  # 70% word match
                return f"https://store.epicgames.com/en-US/p/{slug}"
    
    return None

def search_gog_game(game_name):
    """Search for game on GOG with improved API usage"""
    try:
        # GOG has a search endpoint
        search_url = "https://embed.gog.com/games/ajax/filtered"
        params = {
            'mediaType': 'game',
            'search': game_name,
            'limit': 5
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            products = data.get('products', [])
            if products:
                # Look for exact or close match
                game_lower = game_name.lower()
                for product in products:
                    title = product.get('title', '').lower()
                    slug = product.get('slug', '')
                    
                    # Check for exact match or very close match
                    if (game_lower in title or title in game_lower or
                        len(set(game_lower.split()).intersection(set(title.split()))) >= 2):
                        return f"https://www.gog.com/game/{slug}"
    except Exception as e:
        print(f"Error searching GOG for {game_name}: {e}")
    return None

def search_youtube_trailer(game_name):
    """Search for game trailer on YouTube with improved search terms"""
    if not YOUTUBE_API_KEY:
        print(f"  Warning: No YouTube API key - skipping trailer search")
        return None
        
    try:
        # Try different search combinations
        search_terms = [
            f'{game_name} official trailer',
            f'{game_name} gameplay trailer',
            f'{game_name} launch trailer',
            f'{game_name} trailer'
        ]
        
        for search_term in search_terms:
            params = {
                'part': 'snippet',
                'q': search_term,
                'type': 'video',
                'maxResults': 5,
                'key': YOUTUBE_API_KEY,
                'order': 'relevance'
            }
            
            response = requests.get('https://www.googleapis.com/youtube/v3/search', params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                for item in items:
                    title = item['snippet']['title'].lower()
                    channel = item['snippet']['channelTitle'].lower()
                    
                    # Prioritize official channels and trailer videos
                    if ('official' in title or 'trailer' in title or 
                        'official' in channel or 'games' in channel or
                        'entertainment' in channel or 'nintendo' in channel or
                        'playstation' in channel or 'xbox' in channel):
                        video_id = item['id']['videoId']
                        return f"https://www.youtube.com/watch?v={video_id}"
                
                # If no official trailer found, use first result from first search
                if items and search_term == search_terms[0]:
                    video_id = items[0]['id']['videoId']
                    return f"https://www.youtube.com/watch?v={video_id}"
                    
            time.sleep(0.5)  # Small delay between searches
            
    except Exception as e:
        print(f"Error searching YouTube for {game_name}: {e}")
    return None

def fix_existing_steam_urls():
    """Fix Steam URLs that might be incorrect"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    # Get all games with Steam URLs
    cursor.execute('SELECT id, name, steam_url FROM games WHERE steam_url IS NOT NULL')
    games = cursor.fetchall()
    
    print("🔧 Checking and fixing Steam URLs...")
    
    for game_id, name, current_url in games:
        # Get correct Steam URL
        correct_url = search_steam_game(name)
        if correct_url and correct_url != current_url:
            cursor.execute('UPDATE games SET steam_url = ? WHERE id = ?', (correct_url, game_id))
            print(f"  ✓ Fixed Steam URL for {name}")
            print(f"    Old: {current_url}")
            print(f"    New: {correct_url}")
            time.sleep(1)  # Be nice to Steam API
    
    conn.commit()
    conn.close()

def populate_missing_urls():
    """Populate missing URLs with improved search logic"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    # Get games missing URLs (excluding those that already have them)
    cursor.execute('''SELECT id, name, steam_url, gog_url, epic_url, youtube_trailer 
                      FROM games 
                      WHERE gog_url IS NULL OR epic_url IS NULL OR youtube_trailer IS NULL
                      ORDER BY name''')
    
    games_to_update = cursor.fetchall()
    total_games = len(games_to_update)
    
    print(f"🔍 Found {total_games} games that need URL updates")
    print("=" * 60)
    
    for i, (game_id, name, steam_url, gog_url, epic_url, youtube_trailer) in enumerate(games_to_update, 1):
        print(f"\n[{i}/{total_games}] 🎮 {name}")
        
        updates = {}
        
        # Update GOG URL if missing
        if not gog_url:
            print(f"  🔍 Searching GOG...")
            gog_result = search_gog_game(name)
            if gog_result:
                updates['gog_url'] = gog_result
                print(f"  ✅ Found GOG: {gog_result}")
            else:
                print(f"  ❌ No GOG match")
            time.sleep(1)
        
        # Update Epic URL if missing
        if not epic_url:
            print(f"  🔍 Searching Epic Games Store...")
            epic_result = search_epic_game(name)
            if epic_result:
                updates['epic_url'] = epic_result
                print(f"  ✅ Found Epic: {epic_result}")
            else:
                print(f"  ❌ No Epic match")
        
        # Update YouTube trailer if missing
        if not youtube_trailer:
            print(f"  🔍 Searching YouTube trailers...")
            youtube_result = search_youtube_trailer(name)
            if youtube_result:
                updates['youtube_trailer'] = youtube_result
                print(f"  ✅ Found Trailer: {youtube_result}")
            else:
                print(f"  ❌ No trailer found")
            time.sleep(1)  # YouTube API rate limiting
        
        # Update database
        if updates:
            set_clause = ', '.join([f"{key} = ?" for key in updates.keys()])
            values = list(updates.values()) + [game_id]
            cursor.execute(f"UPDATE games SET {set_clause} WHERE id = ?", values)
            conn.commit()
            print(f"  💾 Updated {len(updates)} URL(s)")
        else:
            print(f"  ℹ️  No updates needed")
        
        # Small delay to be respectful to APIs
        if i % 10 == 0:  # Every 10 games, longer pause
            print("  ⏸️  Pausing for API rate limits...")
            time.sleep(2)
    
    conn.close()
    print(f"\n🎉 URL population complete!")

def main():
    print("🚀 Starting comprehensive URL population...")
    print("\nStep 1: Fixing existing Steam URLs...")
    fix_existing_steam_urls()
    
    print("\nStep 2: Populating missing URLs...")
    populate_missing_urls()
    
    # Final statistics
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    cursor.execute('''SELECT 
                        COUNT(*) as total_games,
                        COUNT(steam_url) as with_steam,
                        COUNT(gog_url) as with_gog,
                        COUNT(epic_url) as with_epic,
                        COUNT(youtube_trailer) as with_trailer
                      FROM games''')
    
    stats = cursor.fetchone()
    conn.close()
    
    print(f"\n📊 Final Statistics:")
    print(f"Total games: {stats[0]}")
    print(f"Steam URLs: {stats[1]}/{stats[0]} ({stats[1]/stats[0]*100:.1f}%)")
    print(f"GOG URLs: {stats[2]}/{stats[0]} ({stats[2]/stats[0]*100:.1f}%)")
    print(f"Epic URLs: {stats[3]}/{stats[0]} ({stats[3]/stats[0]*100:.1f}%)")
    print(f"Trailer URLs: {stats[4]}/{stats[0]} ({stats[4]/stats[0]*100:.1f}%)")

if __name__ == "__main__":
    main()
