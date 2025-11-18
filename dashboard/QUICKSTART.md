# Crawl4AI Dashboard - Quick Start Guide

Get started with the Crawl4AI Dashboard in 3 simple steps!

## Step 1: Install Dependencies

```bash
cd dashboard
pip install -r requirements.txt
```

## Step 2: Start the Dashboard

**Option A - Using the launcher script (easiest):**
```bash
./start_dashboard.sh
```

**Option B - Using Python directly:**
```bash
python3 start_dashboard.py
```

## Step 3: Open Your Browser

Navigate to: **http://localhost:8000**

That's it! You're ready to start crawling.

## Your First Crawl

1. Enter a URL (e.g., `https://news.ycombinator.com`)
2. Click "Start Crawl"
3. Wait for the job to complete
4. Click "View Result" to see the extracted content

## Common Options

### Extract Clean Content
- ✅ Enable "Remove Boilerplate Content"
- ✅ Enable "Generate Markdown"

### Capture Screenshots
- ✅ Enable "Take Screenshot"

### Extract Specific Content
- Set "CSS Selector" to something like:
  - `article` - for article content
  - `.main-content` - for main content area
  - `#post` - for post content

### Handle Dynamic Pages
- ✅ Enable "Scroll Full Page"
- Set "Delay Before Extract" to 2-3 seconds
- Use "Wait For" to wait for specific elements (e.g., `.loaded`)

## Need Help?

See the full [README.md](README.md) for detailed documentation.

## Troubleshooting

**Can't start the server?**
```bash
# Make sure you're in the dashboard directory
cd /path/to/crawl4ai/dashboard

# Install dependencies
pip install -r requirements.txt

# Try again
python3 start_dashboard.py
```

**Port 8000 already in use?**
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9
```

**Browser errors?**
```bash
# Install playwright browsers
playwright install chromium
```

Happy crawling! 🕷️
