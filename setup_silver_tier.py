#!/usr/bin/env python3
"""
AI Employee - Silver Tier Complete Setup Script

This script sets up all dependencies and authorizations for Silver Tier:
1. Installs Python dependencies
2. Sets up Gmail API authorization
3. Sets up LinkedIn authorization
4. Verifies installation

Usage:
    python setup_silver_tier.py
"""

import os
import sys
import subprocess
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent

print("=" * 70)
print(" " * 20 + "AI EMPLOYEE - SILVER TIER SETUP")
print("=" * 70)
print()

def step_header(text):
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)
    print()

def step_success(text):
    print(f"✓ {text}")

def step_error(text):
    print(f"✗ {text}")

# Step 1: Install base dependencies
step_header("Step 1: Installing Python Dependencies")

print("Installing watcher dependencies...")
result = subprocess.run(
    [sys.executable, "-m", "pip", "install", "-r", str(PROJECT_ROOT / 'watchers' / 'requirements.txt')],
    capture_output=True,
    text=True
)
if result.returncode == 0:
    step_success("Watcher dependencies installed")
else:
    step_error(f"Failed to install dependencies: {result.stderr}")
    sys.exit(1)

print("Installing Playwright browsers...")
subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
step_success("Playwright browsers installed")

# Step 2: Setup Gmail
step_header("Step 2: Gmail API Setup")

CREDENTIALS_FILE = PROJECT_ROOT / 'credentials.json'
TOKEN_FILE = PROJECT_ROOT / 'token.json'

if CREDENTIALS_FILE.exists():
    step_success(f"credentials.json found: {CREDENTIALS_FILE}")
    
    if TOKEN_FILE.exists():
        print("⚠ Token file already exists. Skipping Gmail authorization.")
        print("  To re-authorize, delete token.json and run again.")
    else:
        print("Running Gmail authorization...")
        print()
        # Run Gmail auth script
        auth_script = PROJECT_ROOT / 'setup_gmail_auth.py'
        if auth_script.exists():
            subprocess.run([sys.executable, str(auth_script)], check=True)
            step_success("Gmail API authorized")
        else:
            step_error("setup_gmail_auth.py not found")
else:
    step_error("credentials.json not found!")
    print()
    print("To get Gmail credentials:")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Create/select project")
    print("3. Enable Gmail API")
    print("4. Create OAuth 2.0 credentials (Desktop app)")
    print("5. Download credentials.json")
    print(f"6. Save to: {CREDENTIALS_FILE}")
    print()
    response = input("Continue without Gmail? (y/n): ")
    if response.lower() != 'y':
        sys.exit(1)

# Step 3: Setup LinkedIn
step_header("Step 3: LinkedIn Setup")

print("LinkedIn requires a one-time browser login.")
print()
response = input("Do you want to set up LinkedIn now? (y/n): ")

if response.lower() == 'y':
    linkedin_script = PROJECT_ROOT / 'setup_linkedin_auth.py'
    if linkedin_script.exists():
        subprocess.run([sys.executable, str(linkedin_script)], check=True)
        step_success("LinkedIn authorized")
    else:
        step_error("setup_linkedin_auth.py not found")
else:
    print("Skipping LinkedIn setup. You can run it later with:")
    print(f"  python {linkedin_script}")

# Step 4: Verify installation
step_header("Step 4: Verifying Installation")

print("Checking watchers...")
watchers = [
    'watchers/base_watcher.py',
    'watchers/filesystem_watcher.py',
    'watchers/gmail_watcher.py',
    'watchers/whatsapp_watcher.py',
    'watchers/orchestrator.py',
    'watchers/scheduler.py'
]

for watcher in watchers:
    watcher_path = PROJECT_ROOT / watcher
    if watcher_path.exists():
        print(f"  ✓ {watcher}")
    else:
        print(f"  ✗ {watcher} (missing)")

print()
print("Checking skills...")
skills = [
    '.qwen/skills/browsing-with-playwright',
    '.qwen/skills/email-mcp',
    '.qwen/skills/linkedin-posting'
]

for skill in skills:
    skill_path = PROJECT_ROOT / skill
    if skill_path.exists():
        print(f"  ✓ {skill}")
    else:
        print(f"  ✗ {skill} (missing)")

# Step 5: Summary
step_header("Setup Complete!")

print("Silver Tier is now ready!")
print()
print("To start your AI Employee:")
print()
print("1. Start the watchers (open 4 terminal windows):")
print("   Terminal 1: python watchers/filesystem_watcher.py")
print("   Terminal 2: python watchers/gmail_watcher.py")
print("   Terminal 3: python watchers/whatsapp_watcher.py")
print("   Terminal 4: python watchers/orchestrator.py")
print()
print("2. Start Email MCP server:")
print("   python .qwen/skills/email-mcp/scripts/email_mcp_server.py --port 8809")
print()
print("3. Process with Qwen Code:")
print("   cd AI_Employee_Vault")
print("   qwen-code")
print()
print("For more information, see README_SILVER.md")
print()
print("=" * 70)
