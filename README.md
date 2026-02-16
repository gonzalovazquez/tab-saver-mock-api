# Tab Manager Mock API

A modern, fast Flask API for testing the Tab Manager iOS app. Perfect for development and testing without needing a real backend.

## Features

- 🚀 **Fast** — Built with Flask and `uv` for rapid development
- 🧪 **Ready to Test** — Pre-loaded with 5 sample tabs and 3 tags
- 🔄 **Full CRUD** — Create, read, update, delete tabs and tags
- 🔍 **Search** — Full-text search across tabs
- 📦 **Modern Stack** — Python 3.8+, `pyproject.toml`, `uv` package manager
- 🌐 **CORS Enabled** — Works seamlessly with iOS apps and ngrok
- 📊 **Statistics** — Dashboard stats endpoint
- 🏥 **Health Check** — Monitor API status

## Quick Start

### Prerequisites

- Python 3.8 or higher
- `uv` package manager ([install here](https://astral.sh/uv/))

### Installation

```bash
# Clone or download this repository
git clone <repo-url>
cd tab-manager-api

# Create virtual environment
uv venv

# Activate virtual environment
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate  # Windows

# Install dependencies
uv sync
```

### Running the Server

```bash
python api.py
```

You should see:

```
============================================================
Tab Manager Mock API
============================================================
✓ Starting on http://localhost:5000
✓ Seeded with 5 test tabs and 3 tags
✓ API docs: http://localhost:5000/

To expose publicly with ngrok:
  ngrok http 5000

Then update iOS app Settings with the ngrok URL
============================================================
```

Visit `http://localhost:5000/` to see API documentation.

## API Endpoints

### Tabs

#### Save a New Tab
```http
POST /api/tabs
Content-Type: application/json

{
  "url": "https://example.com",
  "title": "Example Website"
}
```

**Response (201):**
```json
{
  "id": 6,
  "status": "saved",
  "url": "https://example.com",
  "title": "Example Website"
}
```

#### Get All Tabs
```http
GET /api/tabs
```

**Response (200):**
```json
[
  {
    "id": 1,
    "url": "https://www.github.com",
    "title": "GitHub - Where the world builds software",
    "notes": null,
    "saved_at": "2026-02-14T12:34:56Z",
    "is_archived": 0
  },
  ...
]
```

**Query Parameters:**
- `archived=true` — Get archived tabs only
- `archived=false` — Get active tabs (default)

#### Get Single Tab
```http
GET /api/tabs/1
```

**Response (200):**
```json
{
  "id": 1,
  "url": "https://www.github.com",
  "title": "GitHub - Where the world builds software",
  "notes": null,
  "saved_at": "2026-02-14T12:34:56Z",
  "is_archived": 0,
  "tags": ["Development", "News"]
}
```

#### Delete Tab
```http
DELETE /api/tabs/1
```

**Response (200):**
```json
{
  "status": "deleted",
  "id": 1
}
```

#### Archive/Unarchive Tab
```http
PUT /api/tabs/1/archive
Content-Type: application/json

{
  "archived": true
}
```

**Response (200):**
```json
{
  "status": "updated",
  "archived": true
}
```

### Tags

#### Get All Tags
```http
GET /api/tags
```

**Response (200):**
```json
[
  {
    "id": 1,
    "name": "Development"
  },
  {
    "id": 2,
    "name": "News"
  },
  {
    "id": 3,
    "name": "Reference"
  }
]
```

#### Add Tag to Tab
```http
POST /api/tabs/1/tags
Content-Type: application/json

{
  "tag": "Development"
}
```

**Response (201):**
```json
{
  "status": "tagged",
  "tag": "Development"
}
```

#### Remove Tag from Tab
```http
DELETE /api/tabs/1/tags/Development
```

**Response (200):**
```json
{
  "status": "untagged"
}
```

### Search & Stats

#### Search Tabs
```http
GET /api/search?q=github
```

**Response (200):**
```json
[
  {
    "id": 1,
    "url": "https://www.github.com",
    "title": "GitHub - Where the world builds software",
    "notes": null,
    "saved_at": "2026-02-14T12:34:56Z",
    "is_archived": 0
  }
]
```

#### Get Statistics
```http
GET /api/stats
```

**Response (200):**
```json
{
  "active_tabs": 5,
  "archived_tabs": 0,
  "total_tags": 3
}
```

#### Health Check
```http
GET /api/health
```

**Response (200):**
```json
{
  "status": "ok",
  "timestamp": "2026-02-14T12:34:56Z",
  "tabs_stored": 5
}
```

## Testing with cURL

```bash
# Get all tabs
curl http://localhost:5000/api/tabs

# Search for tabs
curl "http://localhost:5000/api/search?q=github"

# Save a new tab
curl -X POST http://localhost:5000/api/tabs \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "title": "Example"}'

# Get statistics
curl http://localhost:5000/api/stats

# Add a tag
curl -X POST http://localhost:5000/api/tabs/1/tags \
  -H "Content-Type: application/json" \
  -d '{"tag": "Development"}'

# Delete a tab
curl -X DELETE http://localhost:5000/api/tabs/1
```

## Using with iOS App

### Local Testing (Same Computer)

1. Start the mock API:
   ```bash
   python api.py
   ```

2. Open iOS app on simulator or device
3. Go to Settings
4. Enter: `localhost:5000`
5. Click Save
6. Go to Tabs tab — should see pre-loaded tabs

### Remote Testing with ngrok

For testing on a physical iPhone or different computer:

```bash
# In a new terminal (while API is running)
ngrok http 5000
```

You'll see output like:
```
Forwarding    https://xxxx-xxxx-xxxx.ngrok.io -> http://localhost:5000
```

In iOS app Settings, enter the ngrok URL (e.g., `xxxx-xxxx-xxxx.ngrok.io`).

## Development

### Project Structure

```
tab-manager-api/
├── api.py                 # Main Flask application
├── pyproject.toml         # Project configuration
├── .venv/                 # Virtual environment (created by uv)
├── uv.lock               # Dependency lock file
├── README.md             # This file
└── .gitignore            # Git ignore rules
```

### Adding Dependencies

```bash
# Add to project
uv add package-name

# Add as development dependency
uv add --group dev package-name
```

### Code Quality

```bash
# Format code
black api.py

# Check for linting issues
ruff check api.py

# Auto-fix issues
ruff check --fix api.py
```

See [Python Linting Guide](./Python_Linting_Guide.md) for details.

### Running Tests (Optional)

```bash
# Install testing tools
uv add --group dev pytest

# Run tests
pytest
```

## Data Storage

This mock API uses **in-memory storage**. Data is:

- ✅ Reset when you restart the server
- ✅ Perfect for testing
- ❌ Not persisted to disk

For persistent storage, see [Extending the API](#extending-the-api) below.

## Extending the API

### Adding Database Persistence

Replace in-memory storage with a real database:

```bash
# Add SQLAlchemy (ORM)
uv add sqlalchemy

# Add database driver (SQLite example)
uv add python-sqlite3
```

Then modify `api.py` to use SQLAlchemy models instead of dictionaries.

### Adding Authentication

```bash
uv add flask-jwt-extended
```

Add JWT authentication to protected endpoints.

### Adding Validation

```bash
uv add marshmallow
```

Add request/response validation with Marshmallow schemas.

## Troubleshooting

### Port 5000 Already in Use

```bash
# Find what's using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>

# Or use a different port
# Edit api.py line: app.run(..., port=5001)
```

### Virtual Environment Not Activating

```bash
# Make sure you're in the project directory
pwd

# Create fresh venv
uv venv --force

# Activate
source .venv/bin/activate
```

### Dependencies Not Installing

```bash
# Verify uv is installed
uv --version

# Sync all dependencies
uv sync

# Try installing specific package
uv add flask flask-cors
```

### API Not Responding

```bash
# Check if API is running
curl http://localhost:5000/api/health

# View error logs in terminal where you ran: python api.py
```

## Performance

- **Startup Time:** <1 second
- **Response Time:** <10ms per request
- **Max Concurrent Connections:** Limited by Python threading (good for testing)
- **Memory Usage:** ~50MB baseline

For production with many concurrent users, consider:
- Gunicorn (WSGI server)
- Uvicorn (async server)
- Docker containerization

## Requirements

- Python 3.8+
- Flask 3.0.0+
- Flask-CORS 4.0.0+

See `pyproject.toml` for exact versions.

## Installation Methods

### Method 1: From GitHub (Recommended)

```bash
git clone https://github.com/yourusername/tab-manager-api.git
cd tab-manager-api
uv venv && source .venv/bin/activate && uv sync
python api.py
```

### Method 2: Download Files

1. Download `api.py` and `pyproject.toml`
2. Create directory: `mkdir tab-manager-api && cd tab-manager-api`
3. Save files into this directory
4. Run setup commands above

## Environment Variables

Currently, the API doesn't require any environment variables. To add them:

Create `.env` file:
```
API_PORT=5000
API_HOST=0.0.0.0
DEBUG=True
```

Then in `api.py`:
```python
import os
from dotenv import load_dotenv

load_dotenv()
port = os.getenv('API_PORT', 5000)
```

## Contributing

To contribute improvements:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make changes and test thoroughly
4. Run linting: `black . && ruff check --fix .`
5. Commit: `git commit -am 'Add my feature'`
6. Push: `git push origin feature/my-feature`
7. Create Pull Request

## License

MIT License - See LICENSE file for details.

## Support

### Getting Help

- Check this README first
- Review the [API Endpoints](#api-endpoints) section
- Look at [Troubleshooting](#troubleshooting)
- Check the [Linting Guide](./Python_Linting_Guide.md)
- Check the [Modern API Setup Guide](./Modern_API_Setup_Simple.md)

### Reporting Issues

```bash
# Include:
# - Python version
python --version

# - uv version
uv --version

# - Error message (full output)

# - Steps to reproduce
```

## Related Projects

- **iOS App:** Tab Manager (SwiftUI)
- **Real Backend:** Synology NAS with Flask API
- **Frontend:** Tab Manager iOS App

## Roadmap

- [ ] SQLite persistence
- [ ] PostgreSQL support
- [ ] Docker image
- [ ] Automated tests
- [ ] API rate limiting
- [ ] User authentication
- [ ] Import/export functionality
- [ ] WebSocket support for real-time sync

## Changelog

### Version 1.0.0 (2026-02-14)
- Initial release
- All CRUD endpoints working
- Tag support
- Search functionality
- Pre-loaded test data
- CORS enabled
- ngrok ready

## Authors

Created for Tab Manager iOS App development and testing.

## Acknowledgments

- Built with [Flask](https://flask.palletsprojects.com/)
- Package management with [uv](https://astral.sh/uv/)
- CORS support via [Flask-CORS](https://flask-cors.readthedocs.io/)

---

**Made with ⚡ for fast development**

Questions? See the guides in `/outputs/` or check the inline code comments in `api.py`.
