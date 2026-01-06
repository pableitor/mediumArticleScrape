# Medium Article Scraper

A Python script that scrapes articles from Medium user profiles, bypassing Cloudflare protection and handling infinite scroll to extract 50+ articles.

## Features

- ✅ **Cloudflare Bypass**: Uses `undetected-chromedriver` to avoid bot detection
- ✅ **Persistent Login**: Saves your session so you only need to log in once
- ✅ **Auto-Scrolling**: Automatically scrolls to load more articles (infinite scroll)
- ✅ **Incremental Scraping**: Saves articles as it finds them (crash-resistant)
- ✅ **HTML Export**: Generates a styled HTML file with all scraped articles
- ✅ **Interactive Mode**: Choose how many articles to scrape, or scrape ALL
- ✅ **Command-Line Support**: Can be run with arguments for automation

## Installation

1. **Clone or download this script**

2. **Install dependencies:**
   ```bash
   pip install selenium webdriver-manager undetected-chromedriver
   ```

3. **Ensure Chrome is installed** on your system

## Usage

### Interactive Mode (Recommended)

```bash
python medium_scraper_advanced.py
```

The script will prompt you for:
1. **Username**: Enter a Medium username (or press Enter for default 'coachtony' )
2. **Article limit**: Enter number of articles (or press Enter to scrape ALL)

Then it will:
1. Open a Chrome browser window
2. Wait 10 seconds (log in to Medium if needed on first run)
3. Automatically start scrolling and scraping

### Command-Line Mode

```bash
# Scrape specific number of articles
python medium_scraper_advanced.py [username] [limit]

# Examples:
python medium_scraper_advanced.py coachtony 50
python medium_scraper_advanced.py @coachtony 100
```

## First Run

On your first run:
1. The browser will open and navigate to the Medium profile
2. **Log in to Medium** manually in the browser window (if you want to access more than 10 articles)
3. Wait for the page to fully load
4. The script will automatically start after 10 seconds

Your login session is saved in the `chrome_profile` folder, so subsequent runs won't require login.

## Output

The script generates:
- **Console output**: Displays each article's title, link, summary, and date
- **HTML file**: `articles_[username]_advanced.html` - A styled webpage with all articles
- **Debug file**: `debug.html` - Page source for troubleshooting

## Extracted Data

For each article, the script extracts:
- **Title**: Article headline
- **Link**: Direct URL to the article
- **Summary**: First ~200 characters of the article content
- **Date**: Publication date or relative time (e.g., "3 days ago")

## Important Notes

### Browser Window
- **Keep the browser window visible** while scraping
- Minimizing or switching to another window may cause Chrome to throttle JavaScript execution, which can slow down or stop the scrolling

### Rate Limiting
- Medium may limit how many articles load if you're not logged in
- Logged-in users typically see more articles
- The script uses realistic scrolling delays to avoid triggering rate limits

### Troubleshooting

**Problem**: Script only finds 10 articles
- **Solution**: Make sure you're logged in to Medium during the first run

**Problem**: Cloudflare "Verify you are human" loop
- **Solution**: The script uses `undetected-chromedriver` which should bypass this. If it persists, try:
  - Updating Chrome to the latest version
  - Clearing the `chrome_profile` folder and running again

**Problem**: Browser closes immediately or crashes
- **Solution**: Check that Chrome is properly installed and up to date

**Problem**: "InvalidSessionIdException" error
- **Solution**: Don't close the browser window manually while the script is running

## How It Works

1. **Setup**: Launches Chrome with `undetected-chromedriver` to avoid detection
2. **Navigation**: Opens the Medium profile page
3. **Login**: Waits for you to log in (first run only)
4. **Scrolling**: Repeatedly scrolls to the bottom of the page to trigger lazy-loading
5. **Extraction**: Parses article elements (`<article>` tags) and extracts data
6. **Export**: Generates an HTML file with all collected articles

## Technical Details

- **Browser**: Chrome (automated via Selenium)
- **Anti-Detection**: `undetected-chromedriver` library
- **Profile Storage**: Local `chrome_profile` directory
- **Scroll Strategy**: Scroll to bottom → nudge up → scroll down (triggers infinite scroll)
- **Retry Logic**: Multiple attempts if content doesn't load immediately

## License

This script is provided as-is for educational purposes. Please respect Medium's Terms of Service and use responsibly.

## Credits

Created to help archive and organize Medium articles for personal use.
