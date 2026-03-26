#!/usr/bin/env python3
"""
Gmail API Authorization Script

This script walks you through authorizing the Email MCP skill to access your Gmail.
It creates a token.json file that stores your credentials.

Usage:
    python authorize.py
"""

import os
import json
from pathlib import Path

# Try to import Google libraries
try:
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    import google.auth.exceptions
except ImportError:
    print("Google libraries not installed. Installing...")
    import subprocess
    subprocess.check_call(["pip", "install", 
                          "google-api-python-client", 
                          "google-auth-httplib2", 
                          "google-auth-oauthlib"])
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    import google.auth.exceptions


# Gmail API scopes - MUST include gmail.send
SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.compose',
]

# Paths
SCRIPT_DIR = Path(__file__).parent
CREDENTIALS_FILE = SCRIPT_DIR / 'credentials.json'
TOKEN_FILE = SCRIPT_DIR / 'token.json'


def authorize():
    """
    Authorize Gmail API access and create token.json.
    
    Returns:
        Credentials object if successful, None otherwise
    """
    creds = None
    
    # Load existing token if available
    if TOKEN_FILE.exists():
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
            print(f"✓ Found existing token for: {creds.id_token.get('email', 'unknown') if creds.id_token else 'unknown'}")
        except Exception as e:
            print(f"Warning: Could not load existing token: {e}")
            creds = None
    
    # Refresh valid credentials
    if creds and creds.valid:
        print("✓ Credentials are valid and up-to-date")
        return creds
    
    # Try to refresh expired credentials
    if creds and creds.expired and creds.refresh_token:
        print("Refreshing expired credentials...")
        try:
            creds.refresh(Request())
            save_token(creds)
            print("✓ Credentials refreshed successfully")
            return creds
        except google.auth.exceptions.RefreshError:
            print("Could not refresh credentials. Re-authorizing...")
            creds = None
    
    # Check for credentials.json
    if not CREDENTIALS_FILE.exists():
        print("\n❌ Error: credentials.json not found!")
        print("\nTo get credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download credentials.json")
        print(f"6. Save it to: {CREDENTIALS_FILE}")
        return None
    
    # Start OAuth flow
    print("\n📧 Starting Gmail API authorization...")
    print(f"Scopes: {', '.join(SCOPES)}")
    print("\nOpening browser for authorization...")
    
    try:
        flow = InstalledAppFlow.from_client_secrets_file(
            CREDENTIALS_FILE, SCOPES
        )
        creds = flow.run_local_server(port=0, open_browser=True)
        
        if creds:
            save_token(creds)
            email = creds.id_token.get('email', 'unknown') if creds.id_token else 'unknown'
            print(f"\n✓ Successfully authorized Gmail API for: {email}")
            print(f"✓ Token saved to: {TOKEN_FILE}")
            return creds
    except Exception as e:
        print(f"\n❌ Authorization failed: {e}")
        return None
    
    return None


def save_token(creds: Credentials):
    """Save credentials to token.json."""
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TOKEN_FILE, 'w') as f:
        f.write(creds.to_json())
    # Set restrictive permissions on Unix-like systems
    try:
        os.chmod(TOKEN_FILE, 0o600)
    except Exception:
        pass  # Windows doesn't support chmod


def revoke_access():
    """Revoke Gmail API access and delete token."""
    if TOKEN_FILE.exists():
        TOKEN_FILE.unlink()
        print("✓ Token deleted. Access revoked.")
    else:
        print("No token found. Nothing to revoke.")


def show_status():
    """Show current authorization status."""
    if not CREDENTIALS_FILE.exists():
        print("❌ credentials.json not found")
        return False
    
    if not TOKEN_FILE.exists():
        print("⚠ Not authorized (no token.json)")
        return False
    
    try:
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        if creds.valid:
            email = creds.id_token.get('email', 'unknown') if creds.id_token else 'unknown'
            print(f"✓ Authorized as: {email}")
            return True
        elif creds.expired:
            print("⚠ Credentials expired (run authorize.py to refresh)")
            return False
    except Exception as e:
        print(f"❌ Error reading token: {e}")
        return False
    
    return False


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Gmail API Authorization")
    parser.add_argument("action", choices=["authorize", "revoke", "status"],
                       nargs="?", default="authorize",
                       help="Action to perform")
    
    args = parser.parse_args()
    
    if args.action == "authorize":
        authorize()
    elif args.action == "revoke":
        revoke_access()
    elif args.action == "status":
        show_status()


if __name__ == "__main__":
    main()
