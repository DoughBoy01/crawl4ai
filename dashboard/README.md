# Crawl4AI Dashboard

A simple, user-friendly web interface for Crawl4AI that eliminates the need for terminal commands or code changes.

![Dashboard Preview](https://img.shields.io/badge/Status-Ready-green)

## Features

- 🎯 **Simple Web Interface**: No coding or terminal commands required
- 🚀 **Real-time Monitoring**: Track your crawl jobs in real-time
- 📊 **Multiple Output Formats**: View results as Markdown, JSON, HTML, and more
- 🤖 **LLM Integration**: Optional AI-powered data extraction
- ⚙️ **Advanced Options**: Full control over crawling behavior
- 📸 **Screenshots**: Capture page screenshots
- 🔍 **Content Filtering**: Remove boilerplate and extract relevant content
- 💾 **Job History**: View and manage all your crawl jobs

## Quick Start

### Option 1: Using the Launch Script (Recommended)

```bash
cd dashboard
chmod +x start_dashboard.sh
./start_dashboard.sh
```

The script will:
1. Create a virtual environment (if needed)
2. Install all dependencies
3. Start the dashboard server

### Option 2: Manual Setup

```bash
# Navigate to dashboard directory
cd dashboard

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install ..  # Install crawl4ai from parent directory

# Start the dashboard
python3 start_dashboard.py
```

### Option 3: Direct Python

```bash
cd dashboard/backend
python3 main.py
```

## Accessing the Dashboard

Once started, open your web browser and navigate to:

- **Dashboard UI**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Using the Dashboard

### Basic Crawl

1. Enter a URL in the "Target URL" field
2. (Optional) Adjust settings like minimum word count or CSS selector
3. Click "Start Crawl"
4. Monitor progress in the "Recent Jobs" panel
5. Click "View Result" when complete

### Advanced Features

#### Content Filtering

- **Remove Boilerplate Content**: Automatically removes navigation, ads, and other noise
- **CSS Selector**: Extract only specific parts of the page (e.g., `.main-content`)
- **Minimum Word Count**: Filter out short content blocks

#### Browser Options

- **Headless Mode**: Run browser invisibly (default: enabled)
- **Stealth Mode**: Bypass bot detection systems
- **Custom User Agent**: Pretend to be different browsers

#### JavaScript & Wait Conditions

- **Wait For**: Wait for specific elements to load (CSS selector)
- **Delay**: Add delay before extraction (in seconds)
- **JavaScript Code**: Execute custom JavaScript on the page

#### LLM Extraction

Extract structured data using AI:

1. Enable LLM Extraction in the "🤖 LLM Extraction" section
2. Select provider (OpenAI, Anthropic, Ollama)
3. Enter API token (if required)
4. Provide extraction instructions
5. Get structured JSON output

**Example Instructions**:
- "Extract product name, price, and description"
- "Find all article titles and authors"
- "Get contact information including email and phone"

#### CSS JSON Schema

Extract data using CSS selectors:

```json
{
  "title": "h1.product-title",
  "price": ".price-value",
  "description": ".product-description"
}
```

## API Endpoints

The dashboard exposes a RESTful API:

### Create Job
```bash
POST /api/jobs
Content-Type: application/json

{
  "url": "https://example.com",
  "word_count_threshold": 50,
  "generate_markdown": true
}
```

### Get Job Status
```bash
GET /api/jobs/{job_id}
```

### List All Jobs
```bash
GET /api/jobs?limit=50&status=completed
```

### Get Job Result
```bash
GET /api/jobs/{job_id}/result
```

### Delete Job
```bash
DELETE /api/jobs/{job_id}
```

### Health Check
```bash
GET /api/health
```

## Configuration

### Browser Configuration

The dashboard uses sensible defaults, but you can customize:

- **Headless**: Run browser without GUI
- **Stealth**: Enable anti-detection features
- **User Agent**: Custom browser identification

### Crawler Configuration

- **Word Count Threshold**: Minimum words per content block (default: 50)
- **Cache Mode**: Enable/disable caching
- **Screenshots**: Capture page screenshots
- **Full Page Scan**: Scroll entire page before extraction

## Use Cases

### 1. Article Extraction
```
URL: https://blog.example.com/article
Settings:
  - CSS Selector: article
  - Generate Markdown: ✓
  - Remove Boilerplate: ✓
```

### 2. Product Scraping
```
URL: https://shop.example.com/product/123
Settings:
  - Extraction Type: CSS JSON Schema
  - Schema: {"name": ".product-name", "price": ".price"}
```

### 3. Research with AI
```
URL: https://research.example.com
Settings:
  - Extraction Type: LLM-based
  - Provider: OpenAI
  - Instruction: "Extract key findings and methodology"
```

### 4. Dynamic Content
```
URL: https://dynamic.example.com
Settings:
  - Wait For: .content-loaded
  - Scan Full Page: ✓
  - JavaScript Code: (optional custom scripts)
```

## Troubleshooting

### Dashboard won't start

**Error**: Module not found
```bash
# Make sure dependencies are installed
pip install -r dashboard/requirements.txt
pip install crawl4ai
```

**Error**: Port already in use
```bash
# Change port in start_dashboard.py
# Or kill process using port 8000
lsof -ti:8000 | xargs kill -9
```

### Crawl jobs fail

**Browser not found**:
```bash
# Install playwright browsers
playwright install chromium
```

**Timeout errors**:
- Increase "Delay Before Extract"
- Use "Wait For" to wait for specific elements
- Enable "Scan Full Page" for dynamic content

### LLM extraction not working

- Verify API token is correct
- Check provider is supported (openai, anthropic, ollama)
- For Ollama, ensure server is running locally
- Verify model name is correct

## Architecture

```
dashboard/
├── backend/
│   └── main.py          # FastAPI server
├── frontend/
│   └── index.html       # Web interface
├── requirements.txt     # Python dependencies
├── start_dashboard.py   # Python launcher
├── start_dashboard.sh   # Bash launcher
└── README.md           # This file
```

### Technology Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Vanilla JavaScript (no frameworks)
- **Crawler**: Crawl4AI AsyncWebCrawler
- **Storage**: In-memory (jobs and results)

## Performance

- **Concurrent Jobs**: Multiple jobs run in background tasks
- **Real-time Updates**: Jobs list refreshes every 3 seconds
- **Memory Management**: Large HTML truncated to 100KB
- **Result Limits**: Links (50), Images (20)

## Security Notes

⚠️ **Important**: This dashboard is designed for local use.

For production deployment:
- Add authentication
- Use HTTPS
- Implement rate limiting
- Use persistent database (PostgreSQL, MongoDB)
- Validate all user inputs
- Never expose API tokens in frontend

## Future Enhancements

Potential improvements:
- [ ] User authentication
- [ ] Persistent database storage
- [ ] WebSocket for real-time updates
- [ ] Scheduled/recurring crawls
- [ ] Export results (CSV, JSON, PDF)
- [ ] Batch URL processing
- [ ] Deep crawling visualization
- [ ] Custom extraction templates
- [ ] Job queue management
- [ ] Resource usage monitoring

## Development

### Running in Development Mode

```bash
cd dashboard/backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Adding New Features

The codebase is structured for easy extension:

1. **Backend**: Add endpoints in `backend/main.py`
2. **Frontend**: Modify `frontend/index.html`
3. **Models**: Add Pydantic models for validation

### API Documentation

FastAPI automatically generates interactive API docs:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Support

For issues or questions:
1. Check this README
2. Review the main Crawl4AI documentation
3. Submit an issue on GitHub

## License

This dashboard follows the same license as Crawl4AI.

---

**Made with ❤️ for the Crawl4AI community**
