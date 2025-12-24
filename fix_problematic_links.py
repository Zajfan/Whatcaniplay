import sqlite3

# Known correct URLs for problematic games
MANUAL_FIXES = {
    'Among Us': {
        'steam_url': 'https://store.steampowered.com/app/945360/Among_Us/',
        'gog_url': None,  # Among Us is not available on GOG
        'epic_url': 'https://store.epicgames.com/en-US/p/among-us',
        'youtube_trailer': 'https://www.youtube.com/watch?v=nsJJuBcX4pg'  # Official Among Us trailer
    },
    'Portal': {
        'steam_url': 'https://store.steampowered.com/app/400/Portal/',
        'gog_url': None,  # Portal is not on GOG
        'epic_url': None,  # Portal is not on Epic
        'youtube_trailer': 'https://www.youtube.com/watch?v=TluRVBhmf8w'  # Official Portal trailer
    },
    'Portal 2': {
        'steam_url': 'https://store.steampowered.com/app/620/Portal_2/',
        'gog_url': None,  # Portal 2 is not on GOG
        'epic_url': None,  # Portal 2 is not on Epic
        'youtube_trailer': 'https://www.youtube.com/watch?v=tax4e4hBBZc'  # Official Portal 2 trailer
    },
    'Apex Legends': {
        'steam_url': 'https://store.steampowered.com/app/1172470/Apex_Legends/',
        'gog_url': None,  # Apex Legends is not on GOG
        'epic_url': 'https://store.epicgames.com/en-US/p/apex-legends',
        'youtube_trailer': 'https://www.youtube.com/watch?v=UMJb_mkqynU'  # Official Apex Legends launch trailer
    },
    'Minecraft': {
        'steam_url': None,  # Minecraft is not on Steam (the Steam version is different)
        'gog_url': None,  # Minecraft is not on GOG
        'epic_url': None,  # Minecraft is not on Epic (they have Minecraft Dungeons)
        'youtube_trailer': 'https://www.youtube.com/watch?v=MmB9b5njVbA'  # Official Minecraft trailer
    },
    'Grand Theft Auto V': {
        'steam_url': 'https://store.steampowered.com/app/271590/Grand_Theft_Auto_V/',
        'gog_url': None,  # GTA V is not on GOG
        'epic_url': 'https://store.epicgames.com/en-US/p/grand-theft-auto-v',
        'youtube_trailer': 'https://www.youtube.com/watch?v=QkkoHAzjnUs'  # Official GTA V trailer
    },
    'The Witcher 3: Wild Hunt': {
        'steam_url': 'https://store.steampowered.com/app/292030/The_Witcher_3_Wild_Hunt/',
        'gog_url': 'https://www.gog.com/game/the_witcher_3_wild_hunt',
        'epic_url': 'https://store.epicgames.com/en-US/p/the-witcher-3-wild-hunt',
        'youtube_trailer': 'https://www.youtube.com/watch?v=c0i88t0Kacs'  # Official Witcher 3 trailer
    },
    'Cyberpunk 2077': {
        'steam_url': 'https://store.steampowered.com/app/1091500/Cyberpunk_2077/',
        'gog_url': 'https://www.gog.com/game/cyberpunk_2077',
        'epic_url': None,  # Cyberpunk 2077 is not on Epic
        'youtube_trailer': 'https://www.youtube.com/watch?v=8X2kIfS6fb8'  # Official Cyberpunk 2077 trailer
    },
    'Red Dead Redemption 2': {
        'steam_url': 'https://store.steampowered.com/app/1174180/Red_Dead_Redemption_2/',
        'gog_url': None,  # RDR2 is not on GOG
        'epic_url': 'https://store.epicgames.com/en-US/p/red-dead-redemption-2',
        'youtube_trailer': 'https://www.youtube.com/watch?v=gmA6MrX81z4'  # Official RDR2 trailer
    },
    'Fortnite': {
        'steam_url': None,  # Fortnite is not on Steam
        'gog_url': None,  # Fortnite is not on GOG
        'epic_url': 'https://store.epicgames.com/en-US/p/fortnite',
        'youtube_trailer': 'https://www.youtube.com/watch?v=2gUtfBmw86Y'  # Official Fortnite trailer
    }
}

def apply_manual_fixes():
    """Apply manual fixes for known problematic games"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    print("🔧 Applying manual fixes for known problematic games...")
    print("=" * 60)
    
    fixes_applied = 0
    
    for game_name, fixes in MANUAL_FIXES.items():
        # Check if game exists in database
        cursor.execute("SELECT id FROM games WHERE name = ?", (game_name,))
        result = cursor.fetchone()
        
        if result:
            game_id = result[0]
            updates = []
            values = []
            
            # Build update query for non-None values
            for field, value in fixes.items():
                if value is not None:
                    updates.append(f"{field} = ?")
                    values.append(value)
                else:
                    # Explicitly set to NULL for fields that should be empty
                    updates.append(f"{field} = NULL")
            
            if updates:
                query = f"UPDATE games SET {', '.join(updates)} WHERE id = ?"
                values.append(game_id)
                cursor.execute(query, values)
                
                print(f"✅ Fixed: {game_name}")
                for field, value in fixes.items():
                    status = "✓" if value else "✗"
                    print(f"   {status} {field.replace('_url', '').replace('youtube_trailer', 'trailer').title()}: {'Set' if value else 'Cleared'}")
                
                fixes_applied += 1
        else:
            print(f"⚠️  Game not found: {game_name}")
    
    conn.commit()
    conn.close()
    
    print(f"\n🎉 Applied {fixes_applied} manual fixes!")
    return fixes_applied

def create_manual_override_system():
    """Create a system for manual URL overrides"""
    conn = sqlite3.connect('games.db')
    cursor = conn.cursor()
    
    # Create manual overrides table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS manual_url_overrides (
            id INTEGER PRIMARY KEY,
            game_name TEXT NOT NULL,
            url_type TEXT NOT NULL,  -- 'steam_url', 'gog_url', 'epic_url', 'youtube_trailer'
            correct_url TEXT,
            reason TEXT,
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    
    print("✅ Created manual URL override system")

def main():
    print("🚀 Setting up manual URL fixes...")
    
    # Create override system
    create_manual_override_system()
    
    # Apply known fixes
    fixes_applied = apply_manual_fixes()
    
    print(f"\n📊 Summary:")
    print(f"Manual fixes applied: {fixes_applied}")
    print("Manual override system: Ready")
    
    print(f"\n💡 Next steps:")
    print("1. Run verify_links.py to check for remaining issues")
    print("2. Review link_verification_report.txt for problems")
    print("3. Add more games to MANUAL_FIXES as issues are discovered")

if __name__ == "__main__":
    main()
