"""
WhatsApp Watcher - Monitors WhatsApp Web for important messages.

This watcher uses Playwright to monitor WhatsApp Web for new messages
containing priority keywords and creates action files for Qwen Code to process.

Silver Tier Deliverable: WhatsApp monitoring watcher (Playwright-based)

Note: Be aware of WhatsApp's terms of service when using automation.
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Set

from base_watcher import BaseWatcher, get_vault_path

# Try to import Playwright
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Installing Playwright...")
    import subprocess
    subprocess.check_call(["pip", "install", "playwright"])
    subprocess.check_call(["playwright", "install", "chromium"])
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout


class WhatsAppWatcher(BaseWatcher):
    """
    Watches WhatsApp Web for new messages with priority keywords.
    
    Usage:
        watcher = WhatsAppWatcher(vault_path='/path/to/vault')
        watcher.run()
    
    Note: Requires WhatsApp Web session to be authenticated.
    First run will require QR code scan.
    """
    
    def __init__(self, vault_path: str, session_path: Optional[str] = None,
                 check_interval: int = 60, keywords: Optional[List[str]] = None):
        """
        Initialize the WhatsApp watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            session_path: Path to store browser session data
            check_interval: How often to check for new messages (in seconds)
            keywords: Keywords to prioritize (default: urgent, asap, invoice, payment, help)
        """
        super().__init__(vault_path, check_interval)
        
        # Session path for persistent browser context
        if session_path:
            self.session_path = Path(session_path)
        else:
            self.session_path = self.vault_path.parent / '.whatsapp_session'
        
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Keywords to prioritize
        self.keywords = keywords or ['client', 'meeting', 'deadline', 'project', 'boss']
        
        # Track processed messages to avoid duplicates
        self.processed_messages: Set[str] = set()
        self._load_processed_messages()
        
        self.logger.info(f'Monitoring WhatsApp Web (check interval: {check_interval}s)')
        self.logger.info(f'Priority keywords: {self.keywords}')
        self.logger.info(f'Session path: {self.session_path}')
    
    def _load_processed_messages(self):
        """Load previously processed message hashes from cache."""
        cache_file = self.logs / 'whatsapp_processed.cache'
        if cache_file.exists():
            try:
                content = cache_file.read_text()
                self.processed_messages = set(line.strip() for line in content.split('\n') if line.strip())
                self.logger.info(f'Loaded {len(self.processed_messages)} cached message entries')
            except Exception as e:
                self.logger.warning(f'Could not load cache: {e}')
    
    def _save_processed_messages(self):
        """Save processed message hashes to cache."""
        cache_file = self.logs / 'whatsapp_processed.cache'
        try:
            # Keep only last 500 messages to prevent unbounded growth
            msgs_list = list(self.processed_messages)[-500:]
            cache_file.write_text('\n'.join(msgs_list))
        except Exception as e:
            self.logger.warning(f'Could not save cache: {e}')
    
    def _hash_message(self, chat: str, text: str, timestamp: str) -> str:
        """Create a unique hash for a message."""
        import hashlib
        content = f"{chat}|{text}|{timestamp}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def check_for_updates(self) -> List[Dict]:
        """
        Check WhatsApp Web for new messages with priority keywords.

        Returns:
            List of message dictionaries
        """
        messages = []

        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                self.logger.debug('Launching browser...')
                
                try:
                    browser = p.chromium.launch_persistent_context(
                        user_data_dir=str(self.session_path),
                        headless=False,  # Must be visible for WhatsApp Web
                        channel='chrome',  # Use installed Chrome
                        args=[
                            '--disable-blink-features=AutomationControlled',
                        ]
                    )
                    
                    page = browser.pages[0] if browser.pages else browser.new_page()
                    
                    # Navigate to WhatsApp Web
                    self.logger.debug('Navigating to WhatsApp Web...')
                    page.goto('https://web.whatsapp.com', wait_until="domcontentloaded", timeout=60000)
                    
                    # Wait for chat list to load (or QR code if not authenticated)
                    try:
                        page.wait_for_selector('div[role="grid"]', timeout=60000)
                        self.logger.info("WhatsApp authenticated successfully")
                    except PlaywrightTimeout:
                        self.logger.warning('WhatsApp Web not authenticated. Please scan QR code.')
                        # Save screenshot for debugging
                        screenshot_path = self.logs / f'whatsapp_qr_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                        page.wait_for_timeout(3000)
                        page.screenshot(path=str(screenshot_path))
                        self.logger.info(f'QR code screenshot saved: {screenshot_path}')
                        browser.close()
                        return []
                    
                    # Wait a bit for messages to load
                    page.wait_for_timeout(5000)
                    
                    # Get all chat rows - updated selectors for current WhatsApp Web
                    self.logger.info("Scanning all chats for keyword matching...")
                    
                    # Try multiple selector strategies
                    all_chats = []
                    selectors_to_try = [
                        'div[role="row"]',  # Standard ARIA role
                        'div._ak8l',  # WhatsApp Web class for chat rows
                        'div[data-tab="10"]',  # Data attribute
                        'div._ak8k',  # Another common class
                    ]
                    
                    for selector in selectors_to_try:
                        try:
                            all_chats = page.query_selector_all(selector)
                            if all_chats:
                                self.logger.info(f"Found {len(all_chats)} chats using selector: {selector}")
                                break
                        except Exception as e:
                            self.logger.debug(f"Selector {selector} failed: {e}")
                            continue
                    
                    if not all_chats:
                        # Fallback: try to find any clickable chat
                        self.logger.info("Trying fallback selectors...")
                        try:
                            all_chats = page.query_selector_all('a')
                            self.logger.info(f"Found {len(all_chats)} link elements")
                        except Exception as fallback_err:
                            self.logger.warning(f"Fallback selector failed: {fallback_err}")
                            all_chats = []
                    
                    self.logger.info(f"Total chats to process: {len(all_chats)}")
                    
                    # Process each chat looking for keywords
                    chats_with_keywords = 0
                    
                    for i, chat in enumerate(all_chats[:50]):  # Limit to first 50 chats
                        try:
                            # Get chat name/label - usually first [dir="auto"]
                            name_elem = chat.query_selector('[dir="auto"]')
                            chat_name = name_elem.inner_text() if name_elem else 'Unknown'
                            
                            # Get last message preview - it's typically in a <span> after the name
                            # Try to get all text content and split
                            all_text = chat.inner_text()
                            text_parts = all_text.split('\n')
                            
                            # Message is usually the last non-empty line
                            message_text = ''
                            for part in reversed(text_parts):
                                if part.strip() and part.strip() != chat_name:
                                    message_text = part.strip()
                                    break
                            
                            # If no separate message found, use what we have
                            if not message_text:
                                message_text = all_text.strip()
                            
                            # Skip empty messages
                            if not message_text.strip():
                                self.logger.debug(f"Chat {i}: {chat_name} - Empty message")
                                continue
                            
                            # Get timestamp if available
                            time_elem = chat.query_selector('span[title]')
                            timestamp = time_elem.get_attribute('title') if time_elem else datetime.now().isoformat()
                            
                            # Check if message contains priority keywords
                            message_lower = message_text.lower()
                            matching_keywords = [kw for kw in self.keywords if kw in message_lower]
                            
                            # Log first 10 chats for debugging (sanitize ALL non-ASCII to prevent encoding errors)
                            if i < 10:
                                # Sanitize chat name and message for Windows console
                                safe_chat = chat_name.encode('ascii', errors='replace').decode('ascii')
                                safe_msg = message_text[:60].encode('ascii', errors='replace').decode('ascii')
                                self.logger.info(f"Chat {i}: {safe_chat} | Last Msg: {safe_msg}... | Keywords: {matching_keywords}")

                            if matching_keywords:
                                chats_with_keywords += 1
                                # Sanitize for logging
                                safe_chat_log = chat_name.encode('ascii', errors='replace').decode('ascii')
                                safe_msg_log = message_text[:80].encode('ascii', errors='replace').decode('ascii')
                                self.logger.info(f"KEYWORD MATCH #{chats_with_keywords} - Chat: {safe_chat_log}, Message: {safe_msg_log}, Keywords: {matching_keywords}")
                                
                                # Create unique hash to avoid duplicates
                                msg_hash = self._hash_message(chat_name, message_text, timestamp)
                                
                                if msg_hash not in self.processed_messages:
                                    messages.append({
                                        'chat_name': chat_name,
                                        'message': message_text,
                                        'timestamp': timestamp,
                                        'keywords': matching_keywords,
                                        'hash': msg_hash
                                    })
                                    self.logger.info(f"Found priority message from {chat_name}: {message_text[:50]}...")
                        except Exception as e:
                            self.logger.debug(f'Error processing chat: {e}')
                            continue
                    
                    # Close browser gracefully
                    try:
                        browser.close()
                    except Exception as close_err:
                        self.logger.debug(f'Browser close error (non-critical): {close_err}')
                        
                except Exception as browser_err:
                    # Browser-level error - log and return empty
                    self.logger.error(f'Browser error: {browser_err}')
                    self.logger.info('Browser will be restarted on next check cycle')
                    return []
                    
        except Exception as e:
            self.logger.error(f'Error checking WhatsApp: {e}')
            self.logger.info('Will retry on next check cycle (60 seconds)')

        return messages
    
    def create_action_file(self, message: Dict) -> Path:
        """
        Create a markdown action file for a WhatsApp message.
        
        Args:
            message: Message dictionary from check_for_updates
            
        Returns:
            Path to the created action file
        """
        # Mark as processed
        self.processed_messages.add(message['hash'])
        self._save_processed_messages()
        
        # Create action file
        timestamp = datetime.now().isoformat()
        safe_chat = "".join(c for c in message['chat_name'] if c.isalnum() or c in ' -_')[:30]
        
        filename = f"WHATSAPP_{safe_chat}_{timestamp[:10]}.md"
        filepath = self.needs_action / filename
        
        content = f'''---
type: whatsapp_message
from: {message['chat_name']}
received: {message['timestamp']}
processed_at: {timestamp}
priority: high
status: pending
keywords: {', '.join(message['keywords'])}
---

# WhatsApp Message Received

## Message Information
- **From**: {message['chat_name']}
- **Received**: {message['timestamp']}
- **Priority**: High (contains keywords: {', '.join(message['keywords'])})

## Message Content
{message['message']}

## Suggested Actions
- [ ] Read and understand the message
- [ ] Respond if action is needed
- [ ] Forward to relevant party if needed
- [ ] Archive after processing

## Reply Draft
*Draft your WhatsApp reply here...*

---
*Generated by WhatsAppWatcher v0.1 (Silver Tier)*
'''
        
        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f'Created action file for WhatsApp from {message["chat_name"]}')
        
        return filepath


def main():
    """Main entry point for running the WhatsApp watcher."""
    # Get vault path from environment or use default
    vault_path = os.getenv('AI_EMPLOYEE_VAULT')
    if not vault_path:
        vault_path = get_vault_path()
    
    # Get session path from environment
    session_path = os.getenv('WHATSAPP_SESSION_PATH')
    
    print(f"AI Employee - WhatsApp Watcher (Silver Tier)")
    print(f"Vault: {vault_path}")
    print(f"Session: {session_path or 'default (.whatsapp_session)'}")
    print(f"\n⚠ First run requires QR code scan with WhatsApp mobile app")
    print(f"Press Ctrl+C to stop\n")
    
    watcher = WhatsAppWatcher(
        vault_path=str(vault_path),
        session_path=session_path,
        check_interval=60
    )
    watcher.run()


if __name__ == '__main__':
    main()
