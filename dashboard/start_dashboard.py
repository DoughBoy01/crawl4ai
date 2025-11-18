#!/usr/bin/env python3
"""
Crawl4AI Dashboard Launcher
Simple script to start the dashboard server
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def main():
    print("=" * 60)
    print("🕷️  Crawl4AI Dashboard")
    print("=" * 60)
    print()
    print("Starting server...")
    print("Dashboard will be available at: http://localhost:8000")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    print()

    # Change to backend directory
    backend_dir = Path(__file__).parent / "backend"
    os.chdir(backend_dir)

    # Import and run uvicorn
    import uvicorn
    from main import app

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True
    )

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nShutting down dashboard...")
        print("Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError starting dashboard: {e}")
        print("\nPlease make sure all dependencies are installed:")
        print("  pip install -r dashboard/requirements.txt")
        print("  pip install crawl4ai")
        sys.exit(1)
