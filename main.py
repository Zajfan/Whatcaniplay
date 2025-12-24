import tkinter as tk
from tkinter import ttk, messagebox
import threading
from system_analyzer import SystemAnalyzer
from universal_system_analyzer import UniversalSystemAnalyzer
from universal_compatibility_engine import UniversalCompatibilityEngine
from game_scraper import GameScraper
from database_manager import DatabaseManager

class WhatCanIPlayApp:
    def __init__(self, root):
        self.root = root
        self.root.title("What Can I Play? - Game Compatibility Checker")
        self.root.geometry("800x600")
        self.root.configure(bg='#2c3e50')
        
        # Initialize components
        self.system_analyzer = UniversalSystemAnalyzer()
        self.compatibility_engine = UniversalCompatibilityEngine("games.db")
        self.game_scraper = GameScraper()
        self.db_manager = DatabaseManager("games.db")
        
        self.create_widgets()
        self.analyze_system()
        
    def create_widgets(self):
        # Main frame
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(main_frame, text="What Can I Play?", 
                              font=("Arial", 24, "bold"), fg='#ecf0f1', bg='#2c3e50')
        title_label.pack(pady=(0, 20))
        
        # System info frame
        sys_frame = tk.LabelFrame(main_frame, text="System Information", 
                                 font=("Arial", 12, "bold"), fg='#ecf0f1', bg='#34495e')
        sys_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.system_info_text = tk.Text(sys_frame, height=6, width=80, 
                                       bg='#ecf0f1', fg='#2c3e50', font=("Consolas", 10))
        self.system_info_text.pack(padx=10, pady=10)
        
        # Search frame
        search_frame = tk.Frame(main_frame, bg='#2c3e50')
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, text="Search for a game:", 
                font=("Arial", 12), fg='#ecf0f1', bg='#2c3e50').pack(side=tk.LEFT)
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                               font=("Arial", 12), width=30)
        search_entry.pack(side=tk.LEFT, padx=(10, 5))
        
        search_btn = tk.Button(search_frame, text="Search", command=self.search_game,
                              bg='#3498db', fg='white', font=("Arial", 12))
        search_btn.pack(side=tk.LEFT, padx=5)
        
        refresh_btn = tk.Button(search_frame, text="Refresh Games", command=self.refresh_games,
                               bg='#27ae60', fg='white', font=("Arial", 12))
        refresh_btn.pack(side=tk.RIGHT)
        
        # Games list frame
        games_frame = tk.LabelFrame(main_frame, text="Compatible Games", 
                                   font=("Arial", 12, "bold"), fg='#ecf0f1', bg='#34495e')
        games_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview for games
        columns = ("Game", "Min Requirements", "Recommended", "Compatibility", "Steam", "GOG", "Epic", "Trailer")
        self.games_tree = ttk.Treeview(games_frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.games_tree.heading(col, text=col)
            self.games_tree.column(col, width=120)

        scrollbar = ttk.Scrollbar(games_frame, orient=tk.VERTICAL, command=self.games_tree.yview)
        self.games_tree.configure(yscrollcommand=scrollbar.set)

        self.games_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=10)

        # Bind double-click to open links
        self.games_tree.bind("<Double-1>", self.on_game_link_click)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = tk.Label(self.root, textvariable=self.status_var, 
                             relief=tk.SUNKEN, anchor=tk.W, bg='#ecf0f1', fg='#2c3e50')
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def analyze_system(self):
        """Analyze system hardware and display information"""
        self.status_var.set("Analyzing system...")
        
        def analyze():
            try:
                system_info = self.system_analyzer.get_system_info()
                
                info_text = f"""CPU: {system_info['cpu']}
GPU: {system_info['gpu']}
RAM: {system_info['ram']} GB
Storage: {system_info['storage']} GB
OS: {system_info['os']}
DirectX: {system_info.get('directx', 'Unknown')}"""
                
                self.system_info_text.delete(1.0, tk.END)
                self.system_info_text.insert(1.0, info_text)
                
                self.status_var.set("System analysis complete")
                self.load_compatible_games()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to analyze system: {str(e)}")
                self.status_var.set("System analysis failed")
        
        threading.Thread(target=analyze, daemon=True).start()
        
    def load_compatible_games(self):
        """Load and display compatible games using universal compatibility engine"""
        self.status_var.set("Loading compatible games...")

        def load():
            try:
                system_specs = self.system_analyzer.get_system_specs()
                compatible_games = self.compatibility_engine.get_compatible_games_universal(system_specs)

                # Clear existing items
                for item in self.games_tree.get_children():
                    self.games_tree.delete(item)

                # Add games to tree
                for game in compatible_games:
                    compatibility_explanation = self.compatibility_engine.get_compatibility_explanation(game, system_specs)
                    
                    self.games_tree.insert("", tk.END, values=(
                        game['name'],
                        game['min_requirements'] or 'N/A',
                        game['recommended_requirements'] or 'N/A',
                        compatibility_explanation,
                        "Open" if game.get('steam_url') else "",
                        "Open" if game.get('gog_url') else "",
                        "Open" if game.get('epic_url') else "",
                        "Watch" if game.get('youtube_trailer') else ""
                    ))

                # Show performance recommendations
                recommendations = self.compatibility_engine.get_performance_recommendations(system_specs)
                performance_tier = recommendations['tier'].replace('_', ' ').title()
                
                self.status_var.set(f"Loaded {len(compatible_games)} compatible games | Performance Tier: {performance_tier}")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to load games: {str(e)}")
                self.status_var.set("Failed to load games")

        threading.Thread(target=load, daemon=True).start()
    def on_game_link_click(self, event):
        """Handle double-click on a game link to open store or trailer"""
        item_id = self.games_tree.identify_row(event.y)
        col = self.games_tree.identify_column(event.x)
        if not item_id or not col:
            return
        col_num = int(col.replace('#', ''))
        if col_num < 5:
            return  # Only handle link columns
        game_values = self.games_tree.item(item_id, 'values')
        game_name = game_values[0]
        
        # Map column to URL field
        url_fields = ['steam_url', 'gog_url', 'epic_url', 'youtube_trailer']
        url_field = url_fields[col_num - 5]
        
        # Get game info from database directly
        try:
            import sqlite3
            conn = sqlite3.connect("games.db")
            cursor = conn.cursor()
            cursor.execute(f"SELECT {url_field} FROM games WHERE name = ?", (game_name,))
            result = cursor.fetchone()
            conn.close()
            
            url = result[0] if result and result[0] else None
            if url:
                import webbrowser
                webbrowser.open(url)
        except Exception as e:
            print(f"Error opening game link: {e}")
        
    def search_game(self):
        """Search for a specific game"""
        game_name = self.search_var.get().strip()
        if not game_name:
            messagebox.showwarning("Warning", "Please enter a game name to search")
            return
            
        self.status_var.set(f"Searching for '{game_name}'...")
        
        def search():
            try:
                game_info = self.game_scraper.search_game(game_name)
                if game_info:
                    system_specs = self.system_analyzer.get_system_specs()
                    compatibility = self.calculate_compatibility(game_info, system_specs)
                    
                    result_msg = f"""Game: {game_info['name']}
Minimum Requirements: {game_info.get('min_requirements', 'Unknown')}
Recommended Requirements: {game_info.get('recommended_requirements', 'Unknown')}
Compatibility: {compatibility}"""
                    
                    messagebox.showinfo("Search Result", result_msg)
                else:
                    messagebox.showinfo("Search Result", f"Game '{game_name}' not found")
                    
                self.status_var.set("Search complete")
                
            except Exception as e:
                messagebox.showerror("Error", f"Search failed: {str(e)}")
                self.status_var.set("Search failed")
        
        threading.Thread(target=search, daemon=True).start()
        
    def refresh_games(self):
        """Refresh games database by scraping latest data"""
        self.status_var.set("Refreshing games database...")
        
        def refresh():
            try:
                self.game_scraper.scrape_games()
                self.load_compatible_games()
                messagebox.showinfo("Success", "Games database refreshed successfully!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to refresh database: {str(e)}")
                self.status_var.set("Refresh failed")
        
        threading.Thread(target=refresh, daemon=True).start()
        
    def calculate_compatibility(self, game, system_specs):
        """Calculate game compatibility based on system specs"""
        # This is a simplified compatibility check
        # In a real implementation, you'd compare specific hardware requirements
        
        if not game.get('min_requirements'):
            return "Unknown"
            
        # Simple scoring system
        score = 0
        total_checks = 4
        
        # Check CPU (simplified)
        if system_specs.get('cpu_score', 0) >= game.get('min_cpu_score', 0):
            score += 1
            
        # Check GPU (simplified)
        if system_specs.get('gpu_score', 0) >= game.get('min_gpu_score', 0):
            score += 1
            
        # Check RAM
        if system_specs.get('ram', 0) >= game.get('min_ram', 0):
            score += 1
            
        # Check storage
        if system_specs.get('storage', 0) >= game.get('min_storage', 0):
            score += 1
            
        percentage = (score / total_checks) * 100
        
        if percentage >= 100:
            return "Excellent"
        elif percentage >= 75:
            return "Good"
        elif percentage >= 50:
            return "Fair"
        else:
            return "Poor"

def main():
    root = tk.Tk()
    app = WhatCanIPlayApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
