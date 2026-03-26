#!/usr/bin/env python3
"""
LinkedIn Authorization Setup Script

This script helps you log in to LinkedIn for automated posting.
It creates a persistent browser session that will be used for posting.

Usage:
    python setup_linkedin_auth.py
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Session path
SESSION_PATH = PROJECT_ROOT / '.linkedin_session'

print("=" * 60)
print("AI Employee - LinkedIn Authorization Setup")
print("=" * 60)
print()

# Check for Playwright
print("Step 1: Checking Playwright installation...")
try:
    from playwright.sync_api import sync_playwright
    print("✓ Playwright is installed")
except ImportError:
    print("Installing Playwright...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
    subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
    from playwright.sync_api import sync_playwright
    print("✓ Playwright installed")
print()

# Step 2: Login
print("Step 2: Logging in to LinkedIn...")
print()
print("A browser window will open. Please:")
print("1. Log in to your LinkedIn account")
print("2. Navigate to your feed (linkedin.com/feed)")
print("3. Also visit these pages (helps watcher detect all sections):")
print("   - Messages: linkedin.com/messaging")
print("   - Notifications: linkedin.com/notifications")
print("   - My Network: linkedin.com/mynetwork")
print("4. Close the browser window when done")
print()
input("Press Enter to continue...")

try:
    with sync_playwright() as p:
        # Launch visible browser for login
        browser = p.chromium.launch_persistent_context(
            user_data_dir=str(SESSION_PATH),
            headless=False,  # Visible for login
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox'
            ]
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print("Opening LinkedIn...")
        page.goto('https://www.linkedin.com', timeout=60000)
        
        print("Waiting for you to log in and navigate to feed...")
        print("(Timeout: 5 minutes)")
        print()
        
        try:
            # Wait for user to navigate to feed (indicates successful login)
            page.wait_for_url('https://www.linkedin.com/feed*', timeout=300000)
            
            # Wait a bit for page to fully load
            page.wait_for_timeout(3000)
            
            print()
            print("=" * 60)
            print("✓ LinkedIn Authorization Complete!")
            print("=" * 60)
            print(f"✓ Session saved to: {SESSION_PATH}")
            print()
            print("Next steps:")
            print("1. For POSTING: python .qwen/skills/linkedin-posting/scripts/linkedin_poster.py --content \"Your post\"")
            print("2. For WATCHER: python watchers/linkedin_watcher.py (monitors messages, notifications)")
            print("3. Or create a scheduled post in /Pending_Approval/")
            print()
            
        except Exception as e:
            print()
            print("=" * 60)
            print("⚠ Login timeout or incomplete")
            print("=" * 60)
            print()
            print("The browser was open for 5 minutes but didn't detect")
            print("navigation to the feed. You may need to try again.")
            print()
            print("Troubleshooting:")
            print("1. Make sure you successfully logged in")
            print("2. Navigate to your feed (linkedin.com/feed)")
            print("3. Run this script again to re-attempt")
            
        browser.close()
        
except Exception as e:
    print()
    print("=" * 60)
    print(f"❌ Error: {e}")
    print("=" * 60)
    sys.exit(1)
