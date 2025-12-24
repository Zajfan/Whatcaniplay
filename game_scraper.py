def scrape_pcgamingwiki_for_game(game_name):
    """Scrape PCGamingWiki for a single game's hardware specs"""
    import requests
    from bs4 import BeautifulSoup
    import re
    base_url = "https://www.pcgamingwiki.com"
    search_url = f"{base_url}/w/index.php?search={quote(game_name)}"
    try:
        resp = requests.get(search_url, timeout=10)
        if resp.status_code != 200:
            return None
        soup = BeautifulSoup(resp.content, 'html.parser')
        # Find the first result link
        result_link = None
        from bs4 import Tag
        for a in soup.find_all('a', href=True):
            if isinstance(a, Tag):
                href = a.get('href', None)
                if href and isinstance(href, str) and href.startswith('/wiki/'):
                    result_link = base_url + href
                    break
        if not result_link:
            return None
        # Visit the game page
        resp2 = requests.get(result_link, timeout=10)
        if resp2.status_code != 200:
            return None
        soup2 = BeautifulSoup(resp2.content, 'html.parser')
        # Find requirements table
        min_req = ""
        rec_req = ""
        min_section = soup2.find('th', string=re.compile('Minimum'))
        rec_section = soup2.find('th', string=re.compile('Recommended'))
        min_td = min_section.find_next('td') if min_section else None
        rec_td = rec_section.find_next('td') if rec_section else None
        if min_td:
            min_req = min_td.get_text(separator=' ', strip=True)
        if rec_td:
            rec_req = rec_td.get_text(separator=' ', strip=True)
        min_req_clean = GameScraper.clean_requirements_text(min_req)
        rec_req_clean = GameScraper.clean_requirements_text(rec_req)
        min_cpu_score = GameScraper.extract_cpu_score(min_req_clean)
        min_gpu_score = GameScraper.extract_gpu_score(min_req_clean)
        min_ram = GameScraper.extract_ram_requirement(min_req_clean)
        min_storage = GameScraper.extract_storage_requirement(min_req_clean)
        return {
            'name': game_name,
            'min_requirements': min_req_clean,
            'recommended_requirements': rec_req_clean,
            'min_cpu_score': min_cpu_score,
            'min_gpu_score': min_gpu_score,
            'min_ram': min_ram,
            'min_storage': min_storage
        }
    except Exception as e:
        print(f"PCGamingWiki scraping failed for {game_name}: {e}")
        return None
from dotenv import load_dotenv
load_dotenv()
from bs4 import BeautifulSoup
import re
from urllib.parse import quote

def fetch_epic_store_url(game_name):
    search_url = f"https://store.epicgames.com/en-US/browse?q={quote(game_name)}&sortBy=relevancy"
    import bs4
    try:
        resp = requests.get(search_url, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, 'html.parser')
            for a in soup.find_all('a', href=True):
                if isinstance(a, bs4.element.Tag):
                    href = a.get('href', None)
                    if href and isinstance(href, str) and href.startswith('/en-US/p/'):
                        return f"https://store.epicgames.com{href}"
        return None
    except Exception as e:
        print(f"Epic scrape error: {e}")
        return None

def fetch_gog_store_url(game_name):
    search_url = f"https://www.gog.com/en/games?query={quote(game_name)}"
    import bs4
    try:
        resp = requests.get(search_url, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, 'html.parser')
            for a in soup.find_all('a', href=True):
                if isinstance(a, bs4.element.Tag):
                    href = a.get('href', None)
                    if href and isinstance(href, str) and href.startswith('/game/'):
                        return f"https://www.gog.com{href}"
        return None
    except Exception as e:
        print(f"GOG scrape error: {e}")
        return None
import requests
import sqlite3
import os

# RAWG API endpoint and key (no key needed for basic use)
RAWG_API_URL = "https://api.rawg.io/api/games"
RAWG_API_KEY = os.getenv("RAWG_API_KEY")  # Optional, for higher rate limits

def fetch_rawg_games(page_size=40, max_pages=2):
    print("[DEBUG] Entered fetch_rawg_games. Starting RAWG/PCGamingWiki requirements extraction...")
    games = []
    for page in range(1, max_pages + 1):
        params = {
            "page": page,
            "page_size": page_size,
        }
        try:
            resp = requests.get(RAWG_API_URL, params=params, timeout=10)
            if resp.status_code != 200:
                continue
            data = resp.json()
            for game in data.get("results", []):
                game_name = game.get("name", "Unknown")
                # Fallback scraping from PCGamingWiki
                pcgw_data = scrape_pcgamingwiki_for_game(game_name)
                if pcgw_data:
                    min_req_clean = pcgw_data.get("min_requirements", "")
                    rec_req_clean = pcgw_data.get("recommended_requirements", "")
                    min_cpu_score = pcgw_data.get("min_cpu_score", 0)
                    min_gpu_score = pcgw_data.get("min_gpu_score", 0)
                    min_ram = pcgw_data.get("min_ram", 0)
                    min_storage = pcgw_data.get("min_storage", 0)
                else:
                    min_req_clean = ""
                    rec_req_clean = ""
                    min_cpu_score = 0
                    min_gpu_score = 0
                    min_ram = 0
                    min_storage = 0
                print(f"[DEBUG] RAWG/PCGamingWiki for {game_name}: min_req='{min_req_clean}', rec_req='{rec_req_clean}'")
                print(f"[DEBUG] Scores: CPU={min_cpu_score}, GPU={min_gpu_score}, RAM={min_ram}, Storage={min_storage}")
                games.append({
                    'name': game_name,
                    'min_requirements': min_req_clean,
                    'recommended_requirements': rec_req_clean,
                    'min_cpu_score': min_cpu_score,
                    'min_gpu_score': min_gpu_score,
                    'min_ram': min_ram,
                    'min_storage': min_storage,
                    'steam_url': None,
                    'epic_url': None,
                    'gog_url': None,
                    'youtube_trailer': None
                })
        except Exception as e:
            print(f"RAWG/PCGamingWiki scraping failed: {e}")
            continue
    return games
    return games

def update_games_db(db_path="games.db"):
    print("[DEBUG] update_games_db called. Fetching games from RAWG...")
    games = fetch_rawg_games()
    print(f"Fetched {len(games)} games from RAWG.")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    inserted = 0
    for game in games:
        cursor.execute("""
            INSERT OR IGNORE INTO games (name, min_requirements, recommended_requirements, min_cpu_score, min_gpu_score, min_ram, min_storage, steam_url, epic_url, gog_url, youtube_trailer)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            game["name"],
            game.get("min_requirements"),
            game.get("recommended_requirements"),
            game.get("min_cpu_score", 0),
            game.get("min_gpu_score", 0),
            game.get("min_ram", 0),
            game.get("min_storage", 0),
            game.get("steam_url"),
            game.get("epic_url"),
            game.get("gog_url"),
            game.get("youtube_trailer")
        ))
        inserted += cursor.rowcount
    conn.commit()
    conn.close()
    print(f"Inserted {inserted} new games into the database.")

def scrape_games():
    print("[DEBUG] scrape_games called. Starting update_games_db...")
    update_games_db()
import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin, quote

class GameScraper:
    def scrape_system_requirements_lab_for_game(self, game_name):
        """Scrape System Requirements Lab for a single game's hardware specs"""
        import requests
        from bs4 import BeautifulSoup
        import re
        base_url = "https://www.systemrequirementslab.com"
        search_url = f"{base_url}/lab/search/{game_name.replace(' ', '%20')}"
        try:
            resp = requests.get(search_url, timeout=10)
            if resp.status_code != 200:
                return None
            soup = BeautifulSoup(resp.content, 'html.parser')
            # Find the first game result link
            result_link = None
            import bs4
            for a in soup.find_all('a', href=True):
                if isinstance(a, bs4.element.Tag):
                    href = a.get('href', None)
                    if href and isinstance(href, str) and '/lab/view/' in href:
                        result_link = base_url + href
                        break
            if not result_link:
                return None
            # Visit the game requirements page
            resp2 = requests.get(result_link, timeout=10)
            if resp2.status_code != 200:
                return None
            soup2 = BeautifulSoup(resp2.content, 'html.parser')
            # Find requirements sections
            min_req = ""
            rec_req = ""
            min_section = soup2.find('div', id='minSpecs')
            rec_section = soup2.find('div', id='recSpecs')
            if min_section:
                min_req = min_section.get_text(separator=' ', strip=True)
            if rec_section:
                rec_req = rec_section.get_text(separator=' ', strip=True)
            # Parse hardware specs
            min_req_clean = GameScraper.clean_requirements_text(min_req)
            rec_req_clean = GameScraper.clean_requirements_text(rec_req)
            min_cpu_score = GameScraper.extract_cpu_score(min_req_clean)
            min_gpu_score = GameScraper.extract_gpu_score(min_req_clean)
            min_ram = GameScraper.extract_ram_requirement(min_req_clean)
            min_storage = GameScraper.extract_storage_requirement(min_req_clean)
            return {
                'name': game_name,
                'min_requirements': min_req_clean,
                'recommended_requirements': rec_req_clean,
                'min_cpu_score': min_cpu_score,
                'min_gpu_score': min_gpu_score,
                'min_ram': min_ram,
                'min_storage': min_storage
            }
        except Exception as e:
            print(f"SRL scraping failed for {game_name}: {e}")
            return None
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Game data sources
        self.sources = {
                # 'steam': 'https://store.steampowered.com',
            'systemrequirementslab': 'https://www.systemrequirementslab.com',
            'pcgamingwiki': 'https://www.pcgamingwiki.com'
        }
        
    def scrape_games(self):
        """Scrape games from various sources"""
        print("Starting game scraping process...")
        
        # Note: For this demo, we'll use the existing database data
        # In a real implementation, you could enable actual scraping here
        
        # Call the RAWG/PCGamingWiki scraper function that's already defined
        try:
            print("Using existing RAWG/PCGamingWiki scraper...")
            scrape_games()  # Call the global function
            print("Scraping completed successfully")
            return []  # Return empty as the scraping updates the database directly
        except Exception as e:
            print(f"Error during scraping: {e}")
            return []
    
    
    def scrape_system_requirements_lab(self):
        """Scrape games from System Requirements Lab"""
        games = []
        
        try:
            print("Scraping System Requirements Lab...")
            
            # This would need to be implemented based on the actual site structure
            # For now, return some sample data
            # Scraping logic for System Requirements Lab should be implemented here
            # Currently returns no hardcoded games
            
        except Exception as e:
            print(f"Error scraping System Requirements Lab: {e}")
            
        return games
    
    def search_game(self, game_name):
        """Search for a specific game"""
        try:
            print(f"Searching for game: {game_name}")
            
            # Try searching Steam first
            steam_result = self.search_steam_game(game_name)
            if steam_result:
                return steam_result
            
            # If not found on Steam, try other sources
            # For now, return None if not found
            return None
            
        except Exception as e:
            print(f"Error searching for game: {e}")
            return None
    
    def search_steam_game(self, game_name):
        """Search for a game on Steam"""
        try:
            # Steam search URL
            search_url = f"{self.sources['steam']}/search/?term={quote(game_name)}"
            
            response = self.session.get(search_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find first search result
            from bs4 import Tag
            first_result = soup.find('a', class_='search_result_row')
            if isinstance(first_result, Tag):
                game_link = first_result.get('href', None)
                title_span = first_result.find('span', {'class': 'title'})
                game_title = title_span.get_text(strip=True) if title_span else None
                print(f"[DEBUG] Steam search found: {game_title} ({game_link})")
                return {
                    'name': game_title,
                    'source': 'Steam',
                    'steam_url': game_link
                }
            print("[DEBUG] Steam search found no results.")
            return None
            
        except Exception as e:
            print(f"Error searching Steam: {e}")
            return None
    
    @staticmethod
    def clean_requirements_text(text):
        """Clean and format requirements text"""
        if not text:
            return ""
            
        # Remove extra whitespace and newlines
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove common unwanted phrases
        unwanted_phrases = [
            'System Requirements',
            'Minimum:',
            'Recommended:',
            'Additional Notes:'
        ]
        
        for phrase in unwanted_phrases:
            text = text.replace(phrase, '')
        
        return text.strip()
    
    @staticmethod
    def extract_cpu_score(requirements_text):
        """Extract CPU performance score from requirements text"""
        if not requirements_text:
            return 0
            
        # Simple CPU scoring based on common CPU models
        text_lower = requirements_text.lower()
        
        if any(cpu in text_lower for cpu in ['i7-10', 'i7-11', 'i7-12', 'ryzen 7']):
            return 85
        elif any(cpu in text_lower for cpu in ['i5-10', 'i5-11', 'i5-9', 'ryzen 5']):
            return 70
        elif any(cpu in text_lower for cpu in ['i5-8', 'i5-7', 'i5-6', 'ryzen 3']):
            return 60
        elif any(cpu in text_lower for cpu in ['i5-4', 'i5-3', 'fx-8']):
            return 50
        elif any(cpu in text_lower for cpu in ['i3', 'fx-6']):
            return 40
        else:
            return 45  # Default score
    
    @staticmethod
    def extract_gpu_score(requirements_text):
        """Extract GPU performance score from requirements text"""
        if not requirements_text:
            return 0
        text = requirements_text.lower()
        # Match more GPU models and formats
        if re.search(r'rtx 3080|rtx 3090|rtx 3070|rx 7900|rx 7800|rx 6800|rtx 4080|rtx 4090', text):
            return 95
        elif re.search(r'rtx 3060|rtx 3050|gtx 1660|rx 5600|gtx 1080|gtx 1070|rx 6600', text):
            return 80
        elif re.search(r'gtx 1060|rx 580|rx 480|gtx 970|gtx 1050|rx 470', text):
            return 65
        elif re.search(r'gtx 960|gtx 780|gtx 760|gtx 750|rx 460', text):
            return 50
        elif re.search(r'intel hd|intel uhd|gt 1030|gt 730|gt 710', text):
            return 35
        else:
            return 40  # Default score
    
    @staticmethod
    def extract_ram_requirement(requirements_text):
        """Extract RAM requirement in GB"""
        if not requirements_text:
            return 0
        text = requirements_text.lower()
        # Match formats like '8 gb ram', 'ram: 8gb', 'memory: 8 gb', etc.
        ram_match = re.search(r'(?:ram|memory)[:\s]*([0-9]+)\s*gb', text)
        if ram_match:
            return int(ram_match.group(1))
        return 8  # Default assumption
    
    @staticmethod
    def extract_storage_requirement(requirements_text):
        """Extract storage requirement in GB"""
        if not requirements_text:
            return 0
        text = requirements_text.lower()
        # Match formats like '50 gb available', 'storage: 50gb', 'disk space: 50 gb', etc.
        storage_match = re.search(r'(?:storage|disk space|available)[:\s]*([0-9]+)\s*gb', text)
        if storage_match:
            return int(storage_match.group(1))
        return 50  # Default assumption
