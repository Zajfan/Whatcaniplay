# What Can I Play? - Game Compatibility Checker

A desktop application that analyzes your computer's hardware and shows you which games you can run. The application crawls game websites to gather system requirements and provides compatibility analysis.

## Features

- **System Analysis**: Automatically detects your CPU, GPU, RAM, storage, and OS
- **Game Database**: Includes popular games with their system requirements
- **Compatibility Check**: Shows how well your system can run each game
- **Search Functionality**: Search for specific games to check compatibility
- **Web Scraping**: Updates game database by scraping popular gaming websites
- **User-Friendly GUI**: Clean tkinter interface with dark theme

## Requirements

- Python 3.7 or higher
- Windows OS (for full hardware detection)
- Internet connection (for web scraping features)

<img width="1904" height="1016" alt="2025-08-23 14_55_48-What Can I Play_ - Game Compatibility Checker" src="https://github.com/user-attachments/assets/66fd226a-ec07-484f-b808-50efbd1e54dd" />


## Installation

1. Clone or download this project
2. Install required packages:
   ```
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```
   python main.py
   ```

2. The application will automatically:
   - Analyze your system hardware
   - Load compatible games from the database
   - Display results in an easy-to-read format

3. Use the search feature to check if specific games will run on your system

4. Click "Refresh Games" to update the database with latest game information

## Building to EXE

To create a standalone executable:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```

The executable will be created in the `dist` folder.

## Project Structure

```
whatcaniplay/
├── main.py              # Main GUI application
├── system_analyzer.py   # Hardware detection and analysis
├── game_scraper.py      # Web scraping for game data
├── database_manager.py  # SQLite database operations
├── requirements.txt     # Python dependencies
├── games.db            # SQLite database (created automatically)
└── README.md           # This file
```

## Technical Details

### System Analysis
- Uses `psutil` for cross-platform system information
- Uses `wmi` on Windows for detailed hardware detection
- Provides performance scoring for CPU and GPU compatibility

### Game Data Sources
- Steam Store (popular games and system requirements)
- System Requirements Lab
- PC Gaming Wiki
- Includes sample games for immediate testing

### Database
- SQLite database for storing game information
- Caches system specifications
- Supports search and filtering

### Compatibility Algorithm
- Compares system specifications with game requirements
- Provides ratings: Excellent, Good, Fair, Poor
- Considers CPU, GPU, RAM, and storage requirements

## Extending the Application

### Adding New Game Sources
1. Extend the `GameScraper` class in `game_scraper.py`
2. Add new scraping methods for additional websites
3. Update the `scrape_games()` method to include new sources

### Improving Compatibility Detection
1. Enhance the scoring algorithms in `system_analyzer.py`
2. Add more detailed hardware databases
3. Implement benchmark-based comparisons

### GUI Enhancements
1. Add more visual elements to `main.py`
2. Implement progress bars for long operations
3. Add settings and configuration options

## Limitations

- Web scraping may break if target websites change their structure
- Hardware scoring is simplified and may not reflect real-world performance
- Some hardware detection features are Windows-specific
- Game database needs periodic updates

## Future Enhancements

- Support for macOS and Linux hardware detection
- Integration with Steam library for owned games analysis
- Performance benchmarking integration
- Automatic game database updates
- Cloud-based compatibility database
- Game recommendation system

## License

This project is for educational purposes. Respect the terms of service of websites when scraping data.

## Contributing

Feel free to contribute by:
- Adding support for new game sources
- Improving hardware detection accuracy
- Enhancing the user interface
- Fixing bugs and issues
