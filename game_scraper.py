import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin, quote

class GameScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Game data sources
        self.sources = {
            'steam': 'https://store.steampowered.com',
            'systemrequirementslab': 'https://www.systemrequirementslab.com',
            'pcgamingwiki': 'https://www.pcgamingwiki.com'
        }
        
    def scrape_games(self):
        """Scrape games from various sources"""
        print("Starting game scraping process...")
        
        games = []
        
        # Scrape from Steam (popular games)
        steam_games = self.scrape_steam_popular()
        games.extend(steam_games)
        
        # Scrape from System Requirements Lab
        srl_games = self.scrape_system_requirements_lab()
        games.extend(srl_games)
        
        print(f"Scraped {len(games)} games total")
        return games
    
    def scrape_steam_popular(self):
        """Scrape popular games from Steam"""
        games = []
        
        try:
            print("Scraping Steam popular games...")
            
            # Steam's popular games endpoint (simplified)
            url = f"{self.sources['steam']}/search/?sort_by=_ASC&category1=998"
            
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find game elements (this is a simplified example)
            game_elements = soup.find_all('a', class_='search_result_row')
            
            for game_elem in game_elements[:50]:  # Limit to first 50
                try:
                    game_name = game_elem.find('span', class_='title').text.strip()
                    game_link = game_elem.get('href')
                    
                    # Get game details
                    game_details = self.get_steam_game_details(game_link)
                    if game_details:
                        game_details['name'] = game_name
                        game_details['source'] = 'Steam'
                        games.append(game_details)
                        
                    time.sleep(0.5)  # Be respectful to the server
                    
                except Exception as e:
                    print(f"Error processing Steam game: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error scraping Steam: {e}")
            
        return games
    
    def get_steam_game_details(self, game_url):
        """Get detailed information for a Steam game"""
        try:
            response = self.session.get(game_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract system requirements
            req_section = soup.find('div', class_='game_area_sys_req')
            
            min_req = ""
            rec_req = ""
            
            if req_section:
                # Find minimum requirements
                min_elem = req_section.find('div', class_='game_area_sys_req_leftCol')
                if min_elem:
                    min_req = self.clean_requirements_text(min_elem.get_text())
                
                # Find recommended requirements
                rec_elem = req_section.find('div', class_='game_area_sys_req_rightCol')
                if rec_elem:
                    rec_req = self.clean_requirements_text(rec_elem.get_text())
            
            return {
                'min_requirements': min_req,
                'recommended_requirements': rec_req,
                'min_cpu_score': self.extract_cpu_score(min_req),
                'min_gpu_score': self.extract_gpu_score(min_req),
                'min_ram': self.extract_ram_requirement(min_req),
                'min_storage': self.extract_storage_requirement(min_req)
            }
            
        except Exception as e:
            print(f"Error getting Steam game details: {e}")
            return None
    
    def scrape_system_requirements_lab(self):
        """Scrape games from System Requirements Lab"""
        games = []
        
        try:
            print("Scraping System Requirements Lab...")
            
            # This would need to be implemented based on the actual site structure
            # For now, return some sample data
            sample_games = [
                {
                    'name': 'Cyberpunk 2077',
                    'min_requirements': 'Intel Core i5-3570K or AMD FX-8310, 8 GB RAM, NVIDIA GTX 780 or AMD Radeon RX 470',
                    'recommended_requirements': 'Intel Core i7-4790 or AMD Ryzen 3 3200G, 12 GB RAM, NVIDIA GTX 1060 or AMD Radeon R9 Fury',
                    'source': 'System Requirements Lab',
                    'min_cpu_score': 65,
                    'min_gpu_score': 60,
                    'min_ram': 8,
                    'min_storage': 70
                },
                {
                    'name': 'Red Dead Redemption 2',
                    'min_requirements': 'Intel Core i5-2500K or AMD FX-6300, 8 GB RAM, NVIDIA GTX 770 or AMD Radeon R9 280',
                    'recommended_requirements': 'Intel Core i7-4770K or AMD Ryzen 5 1500X, 12 GB RAM, NVIDIA GTX 1060 or AMD Radeon RX 480',
                    'source': 'System Requirements Lab',
                    'min_cpu_score': 60,
                    'min_gpu_score': 55,
                    'min_ram': 8,
                    'min_storage': 150
                }
            ]
            
            games.extend(sample_games)
            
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
            first_result = soup.find('a', class_='search_result_row')
            
            if first_result:
                game_link = first_result.get('href')
                game_title = first_result.find('span', class_='title').text.strip()
                
                game_details = self.get_steam_game_details(game_link)
                if game_details:
                    game_details['name'] = game_title
                    game_details['source'] = 'Steam'
                    return game_details
            
            return None
            
        except Exception as e:
            print(f"Error searching Steam: {e}")
            return None
    
    def clean_requirements_text(self, text):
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
    
    def extract_cpu_score(self, requirements_text):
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
    
    def extract_gpu_score(self, requirements_text):
        """Extract GPU performance score from requirements text"""
        if not requirements_text:
            return 0
            
        text_lower = requirements_text.lower()
        
        if any(gpu in text_lower for gpu in ['rtx 3080', 'rtx 3070', 'rx 6800']):
            return 90
        elif any(gpu in text_lower for gpu in ['rtx 3060', 'gtx 1660', 'rx 5600']):
            return 70
        elif any(gpu in text_lower for gpu in ['gtx 1060', 'rx 580', 'rx 480']):
            return 60
        elif any(gpu in text_lower for gpu in ['gtx 1050', 'gtx 970', 'rx 470']):
            return 50
        elif any(gpu in text_lower for gpu in ['gtx 960', 'gtx 780']):
            return 45
        else:
            return 40  # Default score
    
    def extract_ram_requirement(self, requirements_text):
        """Extract RAM requirement in GB"""
        if not requirements_text:
            return 0
            
        # Look for RAM mentions
        ram_match = re.search(r'(\d+)\s*gb.*ram|ram.*(\d+)\s*gb', requirements_text.lower())
        
        if ram_match:
            ram_gb = ram_match.group(1) or ram_match.group(2)
            return int(ram_gb)
        
        return 8  # Default assumption
    
    def extract_storage_requirement(self, requirements_text):
        """Extract storage requirement in GB"""
        if not requirements_text:
            return 0
            
        # Look for storage mentions
        storage_match = re.search(r'(\d+)\s*gb.*available|available.*(\d+)\s*gb', requirements_text.lower())
        
        if storage_match:
            storage_gb = storage_match.group(1) or storage_match.group(2)
            return int(storage_gb)
        
        return 50  # Default assumption
