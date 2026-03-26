#!/usr/bin/env python3
"""
Test WhatsApp Web Detection

This script opens WhatsApp Web and shows what it detects.
Run this to debug WhatsApp message detection.

Usage:
    python test_whatsapp.py
"""

import sys
from pathlib import Path

# Add watchers to path
sys.path.insert(0, str(Path(__file__).parent))

from playwright.sync_api import sync_playwright

SESSION_PATH = Path(__file__).parent / '.whatsapp_session'
SESSION_PATH.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("WhatsApp Web Detection Test")
print("=" * 70)
print()
print("Opening WhatsApp Web...")
print()

with sync_playwright() as p:
    browser = p.chromium.launch_persistent_context(
        user_data_dir=str(SESSION_PATH),
        headless=False,
        args=['--disable-blink-features=AutomationControlled']
    )
    
    page = browser.pages[0] if browser.pages else browser.new_page()
    page.goto('https://web.whatsapp.com', wait_until="domcontentloaded", timeout=60000)
    
    print("Waiting for WhatsApp to load (30 seconds)...")
    page.wait_for_timeout(30000)
    
    # Try to detect chats
    print("\nDetecting chats...")
    
    # Find all chat rows
    chats = page.query_selector_all('div[role="listitem"]')
    print(f"Found {len(chats)} chat elements")
    
    # Check each chat
    for i, chat in enumerate(chats[:10]):  # First 10 chats
        try:
            chat_name_elem = chat.query_selector('[dir="auto"]')
            chat_name = chat_name_elem.inner_text() if chat_name_elem else 'Unknown'
            
            # Get message
            message_elem = chat.query_selector('[dir="auto"]:last-child')
            message = message_elem.inner_text() if message_elem else ''
            
            # Check for unread
            chat_html = chat.inner_html()
            has_unread = 'akp8n' in chat_html or 'unread' in chat_html.lower()
            
            print(f"\n{i+1}. {chat_name}")
            print(f"   Message: {message[:60]}...")
            print(f"   Unread: {has_unread}")
            
        except Exception as e:
            print(f"Error processing chat {i}: {e}")
    
    print("\n" + "=" * 70)
    print("Keep this window open to inspect WhatsApp Web structure")
    print("Press Ctrl+C to exit")
    print("=" * 70)
    
    # Keep browser open
    try:
        page.wait_for_timeout(300000)  # 5 minutes
    except KeyboardInterrupt:
        pass
    
    browser.close()
