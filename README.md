# Facebook Events Scraper 🎉

A robust Python-based web scraper that extracts event data from Facebook Events using Playwright. This tool can scrape 100+ events from any location or search query without requiring authentication.

## Features ✨

- **No Login Required**: Scrapes public Facebook events without authentication
- **Smart Pagination**: Automatically scrolls and loads more events (100+ events)
- **Anti-Detection**: Uses stealth settings to avoid bot detection
- **Modal Bypassing**: Handles and dismisses Facebook login popups automatically
- **Flexible Search**: Search events by location, keywords, or scrape all events
- **Data Extraction**: Collects event title, date, location, attendees, URL, and images
- **JSON Output**: Saves scraped data in clean, structured JSON format
- **Robust Error Handling**: Gracefully handles network issues and page changes

## Prerequisites 📋

- Python 3.8 or higher
- pip (Python package installer)

## Installation 🔧

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/facebook-events-scraper.git
cd facebook-events-scraper
```

2. **Create a virtual environment** (recommended)

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Install Playwright browsers**
```bash
playwright install chromium
```

## Usage 🚀

### Basic Commands

**Scrape events from a specific location (e.g., Lahore):**
```bash
python fb_events.py --query "Lahore" --output events_lahore.json
```

**Scrape events with a specific keyword:**
```bash
python fb_events.py --query "music events" --output music_events.json
```

**Scrape specific number of events (default is 100):**
```bash
python fb_events.py --query "California" --output events_california.json --max 200
```

**Run in headless mode (no browser window):**
```bash
python fb_events.py --query "New York" --output events_ny.json --headless
```

**Scrape all Facebook events (no search query):**
```bash
python fb_events.py --output all_events.json
```

### Command-Line Arguments

| Argument | Description | Default | Required |
|----------|-------------|---------|----------|
| `--query` | Search query (location or keywords) | None | No |
| `--output` | Output JSON file path | stdout | No |
| `--max` | Maximum number of events to scrape | 100 | No |
| `--headless` | Run browser in headless mode | False | No |

## Output Format 📄

The scraper outputs JSON with the following structure:

```json
{
  "events": [
    {
      "title": "Tech Conference 2025",
      "date": "SAT, JAN 15 AT 10:00 AM",
      "location": "Convention Center, Lahore",
      "attendees": "245 people interested · 89 going",
      "event_url": "https://www.facebook.com/events/123456789",
      "image_url": "https://scontent.xx.fbcdn.net/...",
      "scraped_at": 1728234567.89
    }
  ]
}
```

## How It Works 🔍

1. **Browser Launch**: Starts Playwright with stealth settings to avoid detection
2. **Navigation**: Goes to Facebook Events search page
3. **Modal Bypass**: Automatically dismisses login/signup modals
4. **Pagination**: Scrolls through the page to load more events
5. **Data Extraction**: Parses event cards and extracts structured data
6. **Deduplication**: Filters out duplicate events by URL
7. **Output**: Saves unique events to JSON file

## Features in Detail 🛠️

### Anti-Bot Detection
- Custom user agent
- Realistic viewport settings
- Randomized scroll patterns
- Human-like timing delays
- WebDriver property masking

### Modal Handling
- Automatic ESC key pressing
- Click-outside-modal detection
- DOM element removal
- Periodic modal cleanup script
- Body overflow reset

### Smart Pagination
- Progressive scrolling (not instant jump to bottom)
- Randomized delays (2-3.5 seconds)
- Occasional upward scrolling (human-like)
- Stops after 8 scrolls with no new content
- Maximum 50 scroll attempts for safety

## Troubleshooting 🐛

**Issue: "Browser not found" error**
```bash
# Reinstall Playwright browsers
playwright install chromium
```

**Issue: Login modal keeps appearing**
- The script automatically handles this, but if it persists:
- Try increasing wait times in the code
- Run in non-headless mode to debug: `python fb_events.py --query "..." --output output.json`

**Issue: No events found**
- Check if Facebook's HTML structure has changed
- Look at `debug_screenshot.png` (auto-generated on failure)
- Try a different search query

**Issue: Scraping stops early**
- Facebook might be rate-limiting
- Try reducing `--max` value
- Add longer delays between scrolls

## Example Use Cases 💡

**Event Planning:**
```bash
python fb_events.py --query "concerts Los Angeles" --output la_concerts.json --max 150
```

**Local Events Discovery:**
```bash
python fb_events.py --query "events near me" --output local_events.json
```

**Research & Analysis:**
```bash
python fb_events.py --query "technology conferences" --output tech_conferences.json --max 300
```

## Project Structure 📁

```
facebook-events-scraper/
├── fb_events.py              # Main scraper script
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── events_lahore.json        # Sample output (Lahore events)
├── events_california.json    # Sample output (California events)
└── venv/                     # Virtual environment (git-ignored)
```

## Dependencies 📦

- `playwright` - Browser automation
- `asyncio` - Async/await support (built-in)
- `argparse` - CLI argument parsing (built-in)

## Contributing 🤝

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Legal Disclaimer ⚖️

This tool is for educational purposes only. Please ensure you:
- Comply with Facebook's Terms of Service
- Respect robots.txt and rate limiting
- Only scrape publicly available data
- Use the data ethically and legally
- Don't overwhelm Facebook's servers

The authors are not responsible for misuse of this tool.

## License 📝

MIT License - feel free to use this project for personal or commercial purposes.

## Acknowledgments 🙏

- Built with [Playwright](https://playwright.dev/)
- Inspired by various web scraping best practices
- Thanks to the open-source community

## Support 💬

If you encounter any issues or have questions:
- Open an issue on GitHub
- Check existing issues for solutions
- Contribute improvements via pull requests

---

**Happy Scraping! 🎉**