#!/usr/bin/env python3
"""
Gmail Authorization Setup Script

This script helps you authorize the AI Employee to access your Gmail.
It uses the credentials.json file in the project root directory.

Usage:
    python setup_gmail_auth.py
"""

import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Check for credentials.json
CREDENTIALS_FILE = PROJECT_ROOT / 'credentials.json'
TOKEN_FILE = PROJECT_ROOT / 'token.json'

print("=" * 60)
print("AI Employee - Gmail Authorization Setup")
print("=" * 60)
print()

# Step 1: Check for credentials.json
print("Step 1: Checking for credentials.json...")
if not CREDENTIALS_FILE.exists():
    print(f"❌ credentials.json not found at: {CREDENTIALS_FILE}")
    print()
    print("To get credentials:")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Create a new project or select existing")
    print("3. Enable Gmail API")
    print("4. Create OAuth 2.0 credentials (Desktop app)")
    print("5. Download credentials.json")
    print(f"6. Save it to: {CREDENTIALS_FILE}")
    sys.exit(1)
else:
    print(f"✓ credentials.json found at: {CREDENTIALS_FILE}")
print()

# Step 2: Install dependencies
print("Step 2: Installing Gmail API dependencies...")
try:
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    print("✓ Dependencies already installed")
except ImportError:
    print("Installing packages...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", 
                          "google-api-python-client", 
                          "google-auth-httplib2", 
                          "google-auth-oauthlib"])
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    print("✓ Dependencies installed")
print()

# Step 3: Check for existing token
print("Step 3: Checking for existing authorization...")
if TOKEN_FILE.exists():
    print(f"⚠ Token file already exists: {TOKEN_FILE}")
    try:
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
        if creds.valid:
            email = creds.id_token.get('email', 'unknown') if creds.id_token else 'unknown'
            print(f"✓ Valid token found for: {email}")
            print()
            response = input("Do you want to re-authorize? (y/n): ")
            if response.lower() != 'y':
                print("✓ Using existing authorization")
                sys.exit(0)
        else:
            print("⚠ Existing token is invalid or expired")
    except Exception as e:
        print(f"⚠ Could not read token: {e}")
print()

# Step 4: Authorize
print("Step 4: Authorizing Gmail API access...")
print()
print("Gmail API Scopes requested:")
SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.compose',
]
for scope in SCOPES:
    print(f"  - {scope}")
print()
print("Opening browser for authorization...")
print("Please sign in with your Google account and grant permissions.")
print()

try:
    flow = InstalledAppFlow.from_client_secrets_file(
        str(CREDENTIALS_FILE), SCOPES
    )
    creds = flow.run_local_server(port=0, open_browser=True)
    
    if creds:
        # Save token to project root
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
        
        # Set restrictive permissions on Unix-like systems
        try:
            os.chmod(TOKEN_FILE, 0o600)
        except Exception:
            pass  # Windows doesn't support chmod
        
        email = creds.id_token.get('email', 'unknown') if creds.id_token else 'unknown'
        print()
        print("=" * 60)
        print("✓ Gmail Authorization Complete!")
        print("=" * 60)
        print(f"✓ Authorized email: {email}")
        print(f"✓ Token saved to: {TOKEN_FILE}")
        print()
        print("Next steps:")
        print("1. Run: python watchers/gmail_watcher.py")
        print("2. The watcher will start monitoring your Gmail")
        print()
        
except Exception as e:
    print()
    print("=" * 60)
    print(f"❌ Authorization failed: {e}")
    print("=" * 60)
    print()
    print("Troubleshooting:")
    print("1. Make sure credentials.json is valid")
    print("2. Check that Gmail API is enabled in Google Cloud Console")
    print("3. Try deleting token.json and running again")
    sys.exit(1)
