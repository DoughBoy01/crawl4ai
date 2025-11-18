#!/usr/bin/env python3
"""
Dashboard Setup Verification Script
Checks if all dependencies are properly installed
"""

import sys
from pathlib import Path

def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor}.{version.micro} (requires 3.8+)")
        return False

def check_module(module_name, package_name=None):
    """Check if a module is installed"""
    if package_name is None:
        package_name = module_name

    try:
        __import__(module_name)
        print(f"  ✓ {package_name}")
        return True
    except ImportError:
        print(f"  ✗ {package_name} (not installed)")
        return False

def check_files():
    """Check if all required files exist"""
    print("\nChecking required files...")
    dashboard_dir = Path(__file__).parent

    required_files = [
        "backend/main.py",
        "frontend/index.html",
        "requirements.txt",
        "start_dashboard.py",
        "README.md",
    ]

    all_exist = True
    for file_path in required_files:
        full_path = dashboard_dir / file_path
        if full_path.exists():
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} (missing)")
            all_exist = False

    return all_exist

def main():
    print("=" * 60)
    print("Crawl4AI Dashboard - Setup Verification")
    print("=" * 60)
    print()

    checks = []

    # Check Python version
    checks.append(check_python_version())
    print()

    # Check required modules
    print("Checking Python dependencies...")
    checks.append(check_module("fastapi"))
    checks.append(check_module("uvicorn"))
    checks.append(check_module("pydantic"))
    print()

    # Check optional modules
    print("Checking optional dependencies...")
    crawl4ai_installed = check_module("crawl4ai")
    checks.append(crawl4ai_installed)

    if crawl4ai_installed:
        try:
            from crawl4ai import AsyncWebCrawler
            print(f"  ✓ AsyncWebCrawler available")
        except ImportError:
            print(f"  ⚠ AsyncWebCrawler not available")
    print()

    # Check files
    checks.append(check_files())
    print()

    # Summary
    print("=" * 60)
    if all(checks):
        print("✓ All checks passed! Dashboard is ready to use.")
        print()
        print("To start the dashboard, run:")
        print("  ./start_dashboard.sh")
        print("  or")
        print("  python3 start_dashboard.py")
        print()
        print("Then open: http://localhost:8000")
    else:
        print("✗ Some checks failed. Please install missing dependencies:")
        print()
        print("  pip install -r requirements.txt")
        print()
        if not crawl4ai_installed:
            print("To install crawl4ai:")
            print("  cd ..")
            print("  pip install .")
    print("=" * 60)

    return 0 if all(checks) else 1

if __name__ == "__main__":
    sys.exit(main())
