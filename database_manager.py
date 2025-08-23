def get_game_by_name(self, name):
        """Fetch a game and its store/trailer links by name"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT name, min_requirements, recommended_requirements, min_cpu_score, min_gpu_score, min_ram, min_storage, source,
                       steam_url, gog_url, epic_url, youtube_trailer
                FROM games WHERE name = ?
            ''', (name,))
            row = cursor.fetchone()
            conn.close()
            if row:
                return {
                    'name': row[0],
                    'min_requirements': row[1],
                    'recommended_requirements': row[2],
                    'min_cpu_score': row[3],
                    'min_gpu_score': row[4],
                    'min_ram': row[5],
                    'min_storage': row[6],
                    'source': row[7],
                    'steam_url': row[8],
                    'gog_url': row[9],
                    'epic_url': row[10],
                    'youtube_trailer': row[11]
                }
            return None
        except Exception as e:
            print(f"Error fetching game by name: {e}")
            return None
import sqlite3
import json
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path="games.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Create games table
            cursor.execute('''
                    CREATE TABLE IF NOT EXISTS games (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        min_requirements TEXT,
                        recommended_requirements TEXT,
                        min_cpu_score INTEGER DEFAULT 0,
                        min_gpu_score INTEGER DEFAULT 0,
                        min_ram INTEGER DEFAULT 0,
                        min_storage INTEGER DEFAULT 0,
                        source TEXT,
                        steam_url TEXT,
                        gog_url TEXT,
                        epic_url TEXT,
                        youtube_trailer TEXT,
                        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE(name, source)
                    )
                ''')
            
            # Create system_specs table for caching system information
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_specs (
                    id INTEGER PRIMARY KEY,
                    cpu_info TEXT,
                    gpu_info TEXT,
                    ram_gb REAL,
                    storage_gb REAL,
                    os_info TEXT,
                    cpu_score INTEGER,
                    gpu_score INTEGER,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            
            # Insert some sample games if database is empty
            if self.is_database_empty():
                self.insert_sample_games()
                
        except Exception as e:
            print(f"Error initializing database: {e}")
    
    def is_database_empty(self):
        """Check if games table is empty"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM games")
            count = cursor.fetchone()[0]
            
            conn.close()
            return count == 0
            
        except Exception as e:
            print(f"Error checking if database is empty: {e}")
            return True
    
    def insert_sample_games(self):
        """Insert sample games for demonstration"""
        sample_games = [
            # Popular AAA Games
            {
                'name': 'Minecraft',
                'min_requirements': 'Intel Core i3-3210 or AMD A8-7600, 4 GB RAM, Intel HD Graphics 4000 or AMD Radeon R5',
                'recommended_requirements': 'Intel Core i5-4690 or AMD A10-7800, 8 GB RAM, NVIDIA GTX 700 or AMD Radeon Rx 200',
                'min_cpu_score': 30,
                'min_gpu_score': 25,
                'min_ram': 4,
                'min_storage': 4,
                'source': 'Sample Data'
            },
            {
                'name': 'Counter-Strike 2',
                'min_requirements': 'Intel Core i5 or AMD Ryzen 5, 8 GB RAM, NVIDIA GTX 1060 or AMD RX 580',
                'recommended_requirements': 'Intel Core i7 or AMD Ryzen 7, 16 GB RAM, NVIDIA RTX 3070 or AMD RX 6700 XT',
                'min_cpu_score': 60,
                'min_gpu_score': 65,
                'min_ram': 8,
                'min_storage': 85,
                'source': 'Sample Data'
            },
            {
                'name': 'The Witcher 3: Wild Hunt',
                'min_requirements': 'Intel CPU Core i5-2500K or AMD Phenom II X4 940, 6 GB RAM, NVIDIA GTX 660 or AMD HD 7870',
                'recommended_requirements': 'Intel CPU Core i7 3770 or AMD FX-8350, 8 GB RAM, NVIDIA GTX 770 or AMD R9 290',
                'min_cpu_score': 55,
                'min_gpu_score': 50,
                'min_ram': 6,
                'min_storage': 50,
                'source': 'Sample Data'
            },
            {
                'name': 'Valorant',
                'min_requirements': 'Intel i3-4150 or AMD A10-5700, 4 GB RAM, Intel HD 3000 or AMD Radeon HD 5450',
                'recommended_requirements': 'Intel i5-4460 or AMD Ryzen 3 1200, 8 GB RAM, NVIDIA GTX 1050 Ti or AMD Radeon R7 370',
                'min_cpu_score': 35,
                'min_gpu_score': 30,
                'min_ram': 4,
                'min_storage': 20,
                'source': 'Sample Data'
            },
            {
                'name': 'Cyberpunk 2077',
                'min_requirements': 'Intel Core i5-3570K or AMD FX-8310, 8 GB RAM, NVIDIA GTX 780 or AMD Radeon RX 470',
                'recommended_requirements': 'Intel Core i7-4790 or AMD Ryzen 3 3200G, 12 GB RAM, NVIDIA GTX 1060 or AMD Radeon R9 Fury',
                'min_cpu_score': 65,
                'min_gpu_score': 60,
                'min_ram': 8,
                'min_storage': 70,
                'source': 'Sample Data'
            },
            {
                'name': 'Red Dead Redemption 2',
                'min_requirements': 'Intel Core i5-2500K or AMD FX-6300, 8 GB RAM, NVIDIA GTX 770 or AMD Radeon R9 280',
                'recommended_requirements': 'Intel Core i7-4770K or AMD Ryzen 5 1500X, 12 GB RAM, NVIDIA GTX 1060 or AMD Radeon RX 480',
                'min_cpu_score': 60,
                'min_gpu_score': 55,
                'min_ram': 8,
                'min_storage': 150,
                'source': 'Sample Data'
            },
            {
                'name': 'Fortnite',
                'min_requirements': 'Intel Core i3-3225 or AMD A10-5700, 4 GB RAM, Intel HD 4000 or AMD Radeon HD 5570',
                'recommended_requirements': 'Intel Core i5-7300U or AMD Ryzen 3 3100, 8 GB RAM, NVIDIA GTX 960 or AMD R9 280',
                'min_cpu_score': 35,
                'min_gpu_score': 35,
                'min_ram': 4,
                'min_storage': 26,
                'source': 'Sample Data'
            },
            {
                'name': 'Apex Legends',
                'min_requirements': 'Intel Core i3-6300 or AMD FX-4350, 6 GB RAM, NVIDIA GT 640 or AMD Radeon HD 7730',
                'recommended_requirements': 'Intel i5-3570T or AMD FX-8350, 8 GB RAM, NVIDIA GTX 970 or AMD R9 290',
                'min_cpu_score': 40,
                'min_gpu_score': 40,
                'min_ram': 6,
                'min_storage': 56,
                'source': 'Sample Data'
            },
            # More AAA Games
            {
                'name': 'Grand Theft Auto V',
                'min_requirements': 'Intel Core 2 Quad CPU Q6600 or AMD Phenom 9850, 4 GB RAM, NVIDIA 9800 GT or AMD HD 4870',
                'recommended_requirements': 'Intel Core i5 3470 or AMD X8 FX-8350, 8 GB RAM, NVIDIA GTX 660 or AMD HD 7870',
                'min_cpu_score': 45,
                'min_gpu_score': 40,
                'min_ram': 4,
                'min_storage': 72,
                'source': 'Sample Data'
            },
            {
                'name': 'Call of Duty: Modern Warfare II',
                'min_requirements': 'Intel Core i3-6100 or AMD Ryzen 3 1200, 8 GB RAM, NVIDIA GTX 960 or AMD RX 470',
                'recommended_requirements': 'Intel Core i5-6600K or AMD Ryzen 5 1600X, 12 GB RAM, NVIDIA GTX 1060 or AMD RX 580',
                'min_cpu_score': 50,
                'min_gpu_score': 55,
                'min_ram': 8,
                'min_storage': 125,
                'source': 'Sample Data'
            },
            {
                'name': 'Elden Ring',
                'min_requirements': 'Intel Core i5-8400 or AMD Ryzen 3 3300X, 12 GB RAM, NVIDIA GTX 1060 or AMD RX 580',
                'recommended_requirements': 'Intel Core i7-8700K or AMD Ryzen 5 3600X, 16 GB RAM, NVIDIA GTX 1070 or AMD RX Vega 56',
                'min_cpu_score': 65,
                'min_gpu_score': 60,
                'min_ram': 12,
                'min_storage': 60,
                'source': 'Sample Data'
            },
            {
                'name': 'God of War',
                'min_requirements': 'Intel i5-2500k or AMD Ryzen 3 1200, 8 GB RAM, NVIDIA GTX 960 or AMD R9 290X',
                'recommended_requirements': 'Intel i5-6600k or AMD Ryzen 5 2400G, 8 GB RAM, NVIDIA GTX 1060 or AMD RX 570',
                'min_cpu_score': 50,
                'min_gpu_score': 55,
                'min_ram': 8,
                'min_storage': 70,
                'source': 'Sample Data'
            },
            {
                'name': 'Horizon Zero Dawn',
                'min_requirements': 'Intel Core i5-2500K or AMD FX 6300, 8 GB RAM, NVIDIA GTX 780 or AMD R9 290',
                'recommended_requirements': 'Intel Core i7-4770K or AMD Ryzen 5 1500X, 16 GB RAM, NVIDIA GTX 1060 or AMD RX 580',
                'min_cpu_score': 55,
                'min_gpu_score': 60,
                'min_ram': 8,
                'min_storage': 100,
                'source': 'Sample Data'
            },
            {
                'name': 'Assassins Creed Valhalla',
                'min_requirements': 'Intel i5-4460 or AMD Ryzen 3 1200, 8 GB RAM, NVIDIA GTX 960 or AMD R9 380',
                'recommended_requirements': 'Intel i7-6700HQ or AMD Ryzen 7 1700, 8 GB RAM, NVIDIA GTX 1080 or AMD RX Vega 64',
                'min_cpu_score': 60,
                'min_gpu_score': 55,
                'min_ram': 8,
                'min_storage': 160,
                'source': 'Sample Data'
            },
            # FPS Games
            {
                'name': 'Overwatch 2',
                'min_requirements': 'Intel Core i3 or AMD Phenom X3 8650, 6 GB RAM, NVIDIA GTX 600 series or AMD Radeon HD 7000',
                'recommended_requirements': 'Intel Core i7 or AMD Ryzen 5, 8 GB RAM, NVIDIA GTX 1060 or AMD R9 380',
                'min_cpu_score': 35,
                'min_gpu_score': 40,
                'min_ram': 6,
                'min_storage': 50,
                'source': 'Sample Data'
            },
            {
                'name': 'DOOM Eternal',
                'min_requirements': 'Intel Core i5 at 3.3 GHz or AMD Ryzen 3 at 3.1 GHz, 8 GB RAM, NVIDIA GTX 1050Ti or AMD RX 470',
                'recommended_requirements': 'Intel Core i7-6700K or AMD Ryzen 7 1800X, 8 GB RAM, NVIDIA GTX 1080 or AMD RX Vega 56',
                'min_cpu_score': 55,
                'min_gpu_score': 50,
                'min_ram': 8,
                'min_storage': 80,
                'source': 'Sample Data'
            },
            {
                'name': 'Rainbow Six Siege',
                'min_requirements': 'Intel Core i3 560 or AMD Phenom II X4 945, 6 GB RAM, NVIDIA GeForce GTX 460 or AMD Radeon HD 5870',
                'recommended_requirements': 'Intel Core i5-2500K or AMD FX-8120, 8 GB RAM, NVIDIA GeForce GTX 670 or AMD Radeon HD 7970',
                'min_cpu_score': 40,
                'min_gpu_score': 35,
                'min_ram': 6,
                'min_storage': 85,
                'source': 'Sample Data'
            },
            # Strategy Games
            {
                'name': 'Civilization VI',
                'min_requirements': 'Intel Core i3 2.5 Ghz or AMD Phenom II 2.6 Ghz, 4 GB RAM, NVIDIA GeForce GTX 450 or AMD Radeon HD 5570',
                'recommended_requirements': 'Intel Core i5 2.5 Ghz or AMD FX 8350 4.0 Ghz, 8 GB RAM, NVIDIA GeForce GTX 770 or AMD Radeon HD 7970',
                'min_cpu_score': 35,
                'min_gpu_score': 30,
                'min_ram': 4,
                'min_storage': 17,
                'source': 'Sample Data'
            },
            {
                'name': 'Age of Empires IV',
                'min_requirements': 'Intel Core i5-6300U or AMD Ryzen 5 2400G, 8 GB RAM, Intel HD 520 or AMD Radeon RX Vega 11',
                'recommended_requirements': 'Intel Core i5-10400 or AMD Ryzen 5 3600X, 16 GB RAM, NVIDIA GeForce GTX 970 or AMD Radeon RX 570',
                'min_cpu_score': 45,
                'min_gpu_score': 35,
                'min_ram': 8,
                'min_storage': 50,
                'source': 'Sample Data'
            },
            # Racing Games
            {
                'name': 'Forza Horizon 5',
                'min_requirements': 'Intel i5-4460 or AMD Ryzen 3 1200, 8 GB RAM, NVIDIA GTX 970 or AMD RX 470',
                'recommended_requirements': 'Intel i5-8400 or AMD Ryzen 5 1500X, 16 GB RAM, NVIDIA GTX 1070 or AMD RX 590',
                'min_cpu_score': 50,
                'min_gpu_score': 55,
                'min_ram': 8,
                'min_storage': 110,
                'source': 'Sample Data'
            },
            {
                'name': 'F1 23',
                'min_requirements': 'Intel Core i3-2130 or AMD FX 4300, 8 GB RAM, NVIDIA GTX 1050 Ti or AMD RX 470',
                'recommended_requirements': 'Intel Core i5 9600K or AMD Ryzen 5 2600X, 16 GB RAM, NVIDIA GTX 1660 Ti or AMD RX 590',
                'min_cpu_score': 40,
                'min_gpu_score': 50,
                'min_ram': 8,
                'min_storage': 80,
                'source': 'Sample Data'
            },
            # Indie/Lighter Games
            {
                'name': 'Among Us',
                'min_requirements': 'Intel SSE2 instruction set support, 1 GB RAM, DX10 capable',
                'recommended_requirements': 'Intel i3 or equivalent, 2 GB RAM, Dedicated graphics card',
                'min_cpu_score': 15,
                'min_gpu_score': 10,
                'min_ram': 1,
                'min_storage': 1,
                'source': 'Sample Data'
            },
            {
                'name': 'Stardew Valley',
                'min_requirements': 'Intel Core 2 Duo E5200, 2 GB RAM, 512 MB video memory',
                'recommended_requirements': 'Intel Core i5, 4 GB RAM, 1 GB video memory',
                'min_cpu_score': 20,
                'min_gpu_score': 15,
                'min_ram': 2,
                'min_storage': 1,
                'source': 'Sample Data'
            },
            {
                'name': 'Terraria',
                'min_requirements': 'Intel Core 2 Duo E5200, 2 GB RAM, 128 MB video memory',
                'recommended_requirements': 'Intel Core i5, 4 GB RAM, 512 MB video memory',
                'min_cpu_score': 20,
                'min_gpu_score': 10,
                'min_ram': 2,
                'min_storage': 1,
                'source': 'Sample Data'
            },
            {
                'name': 'Fall Guys',
                'min_requirements': 'Intel Core i5 or AMD equivalent, 8 GB RAM, NVIDIA GTX 660 or AMD Radeon HD 7950',
                'recommended_requirements': 'Intel Core i5 or AMD equivalent, 8 GB RAM, NVIDIA GTX 1060 or AMD RX 580',
                'min_cpu_score': 40,
                'min_gpu_score': 35,
                'min_ram': 8,
                'min_storage': 2,
                'source': 'Sample Data'
            },
            # MMO Games
            {
                'name': 'World of Warcraft',
                'min_requirements': 'Intel Core i5-760 or AMD FX-8100, 4 GB RAM, NVIDIA GeForce GTX 560 or AMD Radeon HD 7850',
                'recommended_requirements': 'Intel Core i7-4770 or AMD FX-8310, 8 GB RAM, NVIDIA GeForce GTX 960 or AMD Radeon R9 280',
                'min_cpu_score': 45,
                'min_gpu_score': 40,
                'min_ram': 4,
                'min_storage': 100,
                'source': 'Sample Data'
            },
            {
                'name': 'Final Fantasy XIV',
                'min_requirements': 'Intel Core i5 2.4GHz or AMD A8-3800, 4 GB RAM, NVIDIA GeForce GTX 750 or AMD Radeon R7 260X',
                'recommended_requirements': 'Intel Core i7 3GHz or AMD Ryzen 5 2600, 8 GB RAM, NVIDIA GeForce GTX 970 or AMD Radeon RX 480',
                'min_cpu_score': 45,
                'min_gpu_score': 40,
                'min_ram': 4,
                'min_storage': 80,
                'source': 'Sample Data'
            },
            # Simulation Games
            {
                'name': 'Cities: Skylines',
                'min_requirements': 'Intel Core 2 Duo, 4 GB RAM, nVIDIA GeForce GTX 260 or ATI Radeon HD 5670',
                'recommended_requirements': 'Intel Core i5-3470 or AMD FX-6300, 6 GB RAM, nVIDIA GeForce GTX 660 or AMD Radeon HD 7870',
                'min_cpu_score': 35,
                'min_gpu_score': 30,
                'min_ram': 4,
                'min_storage': 4,
                'source': 'Sample Data'
            },
            {
                'name': 'Euro Truck Simulator 2',
                'min_requirements': 'Intel Pentium 4 3.0 GHz or AMD equivalent, 2 GB RAM, GeForce 6600 or Radeon 9500',
                'recommended_requirements': 'Intel Core 2 Duo 3.0 GHz or AMD equivalent, 4 GB RAM, GeForce 8600 or Radeon HD 2600',
                'min_cpu_score': 25,
                'min_gpu_score': 20,
                'min_ram': 2,
                'min_storage': 12,
                'source': 'Sample Data'
            },
            # Horror Games
            {
                'name': 'Phasmophobia',
                'min_requirements': 'Intel Core i5-4590 or AMD Ryzen 5 2600, 8 GB RAM, NVIDIA GTX 970 or AMD Radeon R9 390',
                'recommended_requirements': 'Intel Core i5-4590 or AMD Ryzen 5 2600, 8 GB RAM, NVIDIA GTX 1060 or AMD RX 580',
                'min_cpu_score': 50,
                'min_gpu_score': 55,
                'min_ram': 8,
                'min_storage': 13,
                'source': 'Sample Data'
            },
            {
                'name': 'Resident Evil 4',
                'min_requirements': 'Intel Core i3-8100 or AMD Ryzen 3 1200, 8 GB RAM, NVIDIA GTX 1050 Ti or AMD RX 560',
                'recommended_requirements': 'Intel Core i5-10400 or AMD Ryzen 5 3600, 16 GB RAM, NVIDIA GTX 1070 or AMD RX 6600 XT',
                'min_cpu_score': 45,
                'min_gpu_score': 45,
                'min_ram': 8,
                'min_storage': 60,
                'source': 'Sample Data'
            },
            # Older but Gold Games
            {
                'name': 'Portal 2',
                'min_requirements': 'Intel Core 2 Duo E6600 or AMD Phenom X3 8750, 2 GB RAM, DirectX 9 compatible',
                'recommended_requirements': 'Intel Core 2 Quad Q6600 or AMD Athlon II X4 630, 4 GB RAM, DirectX 9 compatible',
                'min_cpu_score': 25,
                'min_gpu_score': 20,
                'min_ram': 2,
                'min_storage': 8,
                'source': 'Sample Data'
            },
            {
                'name': 'Half-Life 2',
                'min_requirements': 'Intel Pentium 4 1.7GHz, 512 MB RAM, DirectX 8.1 level Graphics Card',
                'recommended_requirements': 'Intel Pentium 4 2.4GHz, 1 GB RAM, DirectX 9 level Graphics Card',
                'min_cpu_score': 15,
                'min_gpu_score': 10,
                'min_ram': 1,
                'min_storage': 15,
                'source': 'Sample Data'
            },
            {
                'name': 'Team Fortress 2',
                'min_requirements': 'Intel Pentium 4 1.7GHz, 512 MB RAM, DirectX 8.1 level Graphics Card',
                'recommended_requirements': 'Intel Pentium 4 3.0GHz, 1 GB RAM, DirectX 9 level Graphics Card',
                'min_cpu_score': 15,
                'min_gpu_score': 10,
                'min_ram': 1,
                'min_storage': 15,
                'source': 'Sample Data'
            },
            # Popular Indie Games
            {
                'name': 'Hades',
                'min_requirements': 'Intel Core i5-2500K or AMD FX-6350, 4 GB RAM, NVIDIA GTX 660 or AMD R7-370',
                'recommended_requirements': 'Intel Core i7-4770K or AMD Ryzen 5 1600, 8 GB RAM, NVIDIA GTX 1060 or AMD RX 580',
                'min_cpu_score': 40,
                'min_gpu_score': 35,
                'min_ram': 4,
                'min_storage': 15,
                'source': 'Sample Data'
            },
            {
                'name': 'Hollow Knight',
                'min_requirements': 'Intel Core 2 Duo E5200, 4 GB RAM, Intel HD Graphics or AMD equivalent',
                'recommended_requirements': 'Intel Core i5, 8 GB RAM, Dedicated graphics card',
                'min_cpu_score': 20,
                'min_gpu_score': 15,
                'min_ram': 4,
                'min_storage': 9,
                'source': 'Sample Data'
            },
            {
                'name': 'Rocket League',
                'min_requirements': 'Intel Core 2 Quad Q8200 or AMD Athlon II X4 620, 4 GB RAM, NVIDIA GTX 260 or ATI 4850',
                'recommended_requirements': 'Intel Core i3-8100 or AMD Ryzen 3 1300X, 8 GB RAM, NVIDIA GTX 1060 or AMD RX 570',
                'min_cpu_score': 30,
                'min_gpu_score': 35,
                'min_ram': 4,
                'min_storage': 20,
                'source': 'Sample Data'
            }
        ]
        
        for game in sample_games:
            self.insert_game(game)
    
    def insert_game(self, game):
        """Insert a game into the database"""
        with self.conn:
            self.conn.execute('''
                INSERT OR IGNORE INTO games (
                    name, min_requirements, recommended_requirements, min_cpu_score, min_gpu_score, min_ram, min_storage, source,
                    steam_url, gog_url, epic_url, youtube_trailer
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                game.get('name'),
                game.get('min_requirements'),
                game.get('recommended_requirements'),
                game.get('min_cpu_score', 0),
                game.get('min_gpu_score', 0),
                game.get('min_ram', 0),
                game.get('min_storage', 0),
                game.get('source', 'Unknown'),
                game.get('steam_url'),
                game.get('gog_url'),
                game.get('epic_url'),
                game.get('youtube_trailer')
            ))
    
    def get_compatible_games(self, system_specs):
        """Get games compatible with the given system specs"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT name, min_requirements, recommended_requirements, 
                       min_cpu_score, min_gpu_score, min_ram, min_storage, source
                FROM games
                ORDER BY name
            ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            games = []
            for row in rows:
                game = {
                    'name': row[0],
                    'min_requirements': row[1],
                    'recommended_requirements': row[2],
                    'min_cpu_score': row[3],
                    'min_gpu_score': row[4],
                    'min_ram': row[5],
                    'min_storage': row[6],
                    'source': row[7]
                }
                
                # Check basic compatibility
                if self.is_game_compatible(game, system_specs):
                    games.append(game)
            
            return games
            
        except Exception as e:
            print(f"Error getting compatible games: {e}")
            return []
    
    def is_game_compatible(self, game, system_specs):
        """Check if a game is compatible with system specs"""
        try:
            # Basic compatibility check
            cpu_ok = system_specs.get('cpu_score', 0) >= game.get('min_cpu_score', 0)
            gpu_ok = system_specs.get('gpu_score', 0) >= game.get('min_gpu_score', 0)
            ram_ok = system_specs.get('ram', 0) >= game.get('min_ram', 0)
            storage_ok = system_specs.get('storage', 0) >= game.get('min_storage', 0)
            
            # Return true if at least 75% of requirements are met
            requirements_met = sum([cpu_ok, gpu_ok, ram_ok, storage_ok])
            return requirements_met >= 3
            
        except Exception as e:
            print(f"Error checking game compatibility: {e}")
            return False
    
    def search_games(self, search_term):
        """Search for games by name"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT name, min_requirements, recommended_requirements, 
                       min_cpu_score, min_gpu_score, min_ram, min_storage, source
                FROM games
                WHERE name LIKE ?
                ORDER BY name
            ''', (f'%{search_term}%',))
            
            rows = cursor.fetchall()
            conn.close()
            
            games = []
            for row in rows:
                games.append({
                    'name': row[0],
                    'min_requirements': row[1],
                    'recommended_requirements': row[2],
                    'min_cpu_score': row[3],
                    'min_gpu_score': row[4],
                    'min_ram': row[5],
                    'min_storage': row[6],
                    'source': row[7]
                })
            
            return games
            
        except Exception as e:
            print(f"Error searching games: {e}")
            return []
    
    def update_system_specs(self, system_specs):
        """Update cached system specifications"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Delete existing specs (we only keep one record)
            cursor.execute("DELETE FROM system_specs")
            
            # Insert new specs
            cursor.execute('''
                INSERT INTO system_specs 
                (cpu_info, gpu_info, ram_gb, storage_gb, os_info, cpu_score, gpu_score, last_updated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                system_specs.get('cpu', ''),
                system_specs.get('gpu', ''),
                system_specs.get('ram', 0),
                system_specs.get('storage', 0),
                system_specs.get('os', ''),
                system_specs.get('cpu_score', 0),
                system_specs.get('gpu_score', 0),
                datetime.now()
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Error updating system specs: {e}")
    
    def get_system_specs(self):
        """Get cached system specifications"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT cpu_info, gpu_info, ram_gb, storage_gb, os_info, cpu_score, gpu_score
                FROM system_specs
                ORDER BY last_updated DESC
                LIMIT 1
            ''')
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'cpu': row[0],
                    'gpu': row[1],
                    'ram': row[2],
                    'storage': row[3],
                    'os': row[4],
                    'cpu_score': row[5],
                    'gpu_score': row[6]
                }
            
            return {}
            
        except Exception as e:
            print(f"Error getting system specs: {e}")
            return {}
    
    def get_game_count(self):
        """Get total number of games in database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM games")
            count = cursor.fetchone()[0]
            
            conn.close()
            return count
            
        except Exception as e:
            print(f"Error getting game count: {e}")
            return 0
