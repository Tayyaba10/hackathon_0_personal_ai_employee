#!/usr/bin/env python3
"""
AI Employee - Silver Tier Verification Script

Run this script to verify all Silver Tier components are properly installed and configured.

Usage:
    python verify_silver_tier.py
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent

print("=" * 70)
print(" " * 25 + "SILVER TIER VERIFICATION")
print("=" * 70)
print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

def check_file(path, description):
    """Check if a file exists."""
    if path.exists():
        print(f"[OK] {description}: {path}")
        return True
    else:
        print(f"[MISSING] {description}: {path}")
        return False

def check_dir(path, description):
    """Check if a directory exists."""
    if path.is_dir():
        print(f"[OK] {description}: {path}")
        return True
    else:
        print(f"[MISSING] {description}: {path}")
        return False

def check_python_syntax(path):
    """Check if Python file has valid syntax."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "py_compile", str(path)],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print(f"  [OK] Syntax OK")
            return True
        else:
            print(f"  [ERROR] Syntax Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"  [ERROR] Error: {e}")
        return False

def check_import(module_name):
    """Check if a Python module can be imported."""
    try:
        __import__(module_name)
        print(f"[OK] {module_name} imported successfully")
        return True
    except ImportError as e:
        print(f"[ERROR] {module_name} import failed: {e}")
        return False

# Track overall status
all_passed = True

# Section 1: Core Files
print("\n" + "=" * 70)
print("SECTION 1: Core Files")
print("=" * 70)

files_to_check = [
    (PROJECT_ROOT / 'credentials.json', "Gmail Credentials"),
    (PROJECT_ROOT / 'token.json', "Gmail Token (authorization)"),
    (PROJECT_ROOT / 'README.md', "Bronze Tier Documentation"),
    (PROJECT_ROOT / 'README_SILVER.md', "Silver Tier Documentation"),
    (PROJECT_ROOT / 'SILVER_QUICKSTART.md', "Quick Start Guide"),
]

for file_path, description in files_to_check:
    if not check_file(file_path, description):
        all_passed = False

# Section 2: Watchers
print("\n" + "=" * 70)
print("SECTION 2: Watcher Scripts")
print("=" * 70)

watchers_dir = PROJECT_ROOT / 'watchers'
check_dir(watchers_dir, "Watchers directory")

watcher_files = [
    'base_watcher.py',
    'filesystem_watcher.py',
    'gmail_watcher.py',
    'whatsapp_watcher.py',
    'linkedin_watcher.py',
    'orchestrator.py',
    'scheduler.py',
]

for watcher in watcher_files:
    watcher_path = watchers_dir / watcher
    if check_file(watcher_path, watcher):
        check_python_syntax(watcher_path)
    else:
        all_passed = False

# Section 3: Skills
print("\n" + "=" * 70)
print("SECTION 3: Agent Skills (MCP Servers)")
print("=" * 70)

skills_dir = PROJECT_ROOT / '.qwen' / 'skills'
check_dir(skills_dir, "Skills directory")

# Check browsing-with-playwright
browsing_dir = skills_dir / 'browsing-with-playwright'
check_dir(browsing_dir, "browsing-with-playwright skill")

# Check email-mcp
email_dir = skills_dir / 'email-mcp'
check_dir(email_dir, "email-mcp skill")
check_file(email_dir / 'SKILL.md', "email-mcp documentation")
check_file(email_dir / 'scripts' / 'email_mcp_server.py', "Email MCP server")
check_file(email_dir / 'scripts' / 'authorize.py', "Gmail authorization script")
check_file(email_dir / 'scripts' / 'credentials.json', "Gmail credentials in skill")

# Check linkedin-posting
linkedin_dir = skills_dir / 'linkedin-posting'
check_dir(linkedin_dir, "linkedin-posting skill")
check_file(linkedin_dir / 'SKILL.md', "LinkedIn documentation")
check_file(linkedin_dir / 'scripts' / 'linkedin_poster.py', "LinkedIn poster script")

# Section 4: Setup Scripts
print("\n" + "=" * 70)
print("SECTION 4: Setup Scripts")
print("=" * 70)

setup_scripts = [
    (PROJECT_ROOT / 'setup_silver_tier.py', "Complete setup script"),
    (PROJECT_ROOT / 'setup_gmail_auth.py', "Gmail authorization"),
    (PROJECT_ROOT / 'setup_linkedin_auth.py', "LinkedIn authorization"),
]

for script_path, description in setup_scripts:
    if check_file(script_path, description):
        check_python_syntax(script_path)
    else:
        all_passed = False

# Section 5: Obsidian Vault
print("\n" + "=" * 70)
print("SECTION 5: Obsidian Vault Structure")
print("=" * 70)

vault_dir = PROJECT_ROOT / 'AI_Employee_Vault'
check_dir(vault_dir, "AI Employee Vault")

vault_folders = [
    'Inbox',
    'Needs_Action',
    'Done',
    'Plans',
    'Pending_Approval',
    'Approved',
    'Rejected',
    'Logs',
    'Accounting',
    'Briefings',
    'In_Progress',
]

for folder in vault_folders:
    check_dir(vault_dir / folder, folder)

vault_files = [
    (vault_dir / 'Dashboard.md', "Dashboard"),
    (vault_dir / 'Company_Handbook.md', "Company Handbook"),
    (vault_dir / 'Business_Goals.md', "Business Goals"),
]

for file_path, description in vault_files:
    check_file(file_path, description)

# Section 6: Python Dependencies
print("\n" + "=" * 70)
print("SECTION 6: Python Dependencies")
print("=" * 70)

dependencies = [
    ('google.oauth2.credentials', "Google Auth"),
    ('googleapiclient.discovery', "Gmail API Client"),
    ('playwright.sync_api', "Playwright"),
    ('yaml', "PyYAML"),
    ('flask', "Flask (MCP Server)"),
]

for module, description in dependencies:
    try:
        __import__(module)
        print(f"[OK] {description} ({module})")
    except ImportError as e:
        print(f"[MISSING] {description}: {e}")
        all_passed = False

# Section 7: Authorization Status
print("\n" + "=" * 70)
print("SECTION 7: Authorization Status")
print("=" * 70)

# Gmail
token_file = PROJECT_ROOT / 'token.json'
if token_file.exists():
    print("[OK] Gmail API: Authorized (token.json exists)")
else:
    print("[WAITING] Gmail API: Not authorized (run setup_gmail_auth.py)")

# LinkedIn
linkedin_session = PROJECT_ROOT / '.linkedin_session'
if linkedin_session.exists() and any(linkedin_session.iterdir()):
    print("[OK] LinkedIn: Session found")
else:
    print("[WAITING] LinkedIn: Not authenticated (run setup_linkedin_auth.py)")

# Final Summary
print("\n" + "=" * 70)
print("VERIFICATION SUMMARY")
print("=" * 70)

if all_passed:
    print("\n[OK] ALL CHECKS PASSED!")
    print("\nSilver Tier is fully installed and configured.")
    print("\nTo start your AI Employee:")
    print("  1. python watchers/filesystem_watcher.py")
    print("  2. python watchers/gmail_watcher.py")
    print("  3. python watchers/whatsapp_watcher.py")
    print("  4. python watchers/orchestrator.py")
    print("  5. python .qwen/skills/email-mcp/scripts/email_mcp_server.py --port 8809")
    print("  6. cd AI_Employee_Vault && qwen-code")
else:
    print("\n[WARNING] SOME CHECKS FAILED")
    print("\nPlease review the errors above and run:")
    print("  python setup_silver_tier.py")
    print("\nThis will install missing dependencies and guide you through setup.")

print("\n" + "=" * 70)

sys.exit(0 if all_passed else 1)
