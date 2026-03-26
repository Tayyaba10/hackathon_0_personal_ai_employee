"""
LinkedIn Watcher - Monitors LinkedIn for notifications, messages, and engagement.

This watcher uses Playwright to monitor LinkedIn Web for:
- New connection requests
- New messages
- Post engagement (likes, comments)
- Job alerts
- Mention notifications

Silver Tier Deliverable: LinkedIn monitoring watcher (Playwright-based)

Usage:
    python linkedin_watcher.py
"""

import os
import json
import hashlib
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


class LinkedInWatcher(BaseWatcher):
    """
    Watches LinkedIn for new notifications, messages, and engagement.
    
    Usage:
        watcher = LinkedInWatcher(vault_path='/path/to/vault')
        watcher.run()
    
    Note: Requires LinkedIn Web session to be authenticated.
    First run will require manual login.
    """
    
    def __init__(self, vault_path: str, session_path: Optional[str] = None,
                 check_interval: int = 300, keywords: Optional[List[str]] = None):
        """
        Initialize the LinkedIn watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            session_path: Path to store browser session data
            check_interval: How often to check for new activity (in seconds)
            keywords: Keywords to prioritize in messages/notifications
        """
        super().__init__(vault_path, check_interval)
        
        # Session path for persistent browser context
        if session_path:
            self.session_path = Path(session_path)
        else:
            self.session_path = self.vault_path.parent / '.linkedin_session'
        
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Keywords to prioritize
        self.keywords = keywords or [
            'hiring', 'job', 'opportunity', 'interview',
            'message', 'connect', 'congratulations',
            'invoice', 'payment', 'business', 'project',
            'urgent', 'asap', 'meeting'
        ]
        
        # Track processed notifications to avoid duplicates
        self.processed_notifications: Set[str] = set()
        self._load_processed_notifications()
        
        # Notification types to monitor
        self.monitor_types = {
            'messages': True,
            'connection_requests': True,
            'notifications': True,
            'post_engagement': True
        }
        
        self.logger.info(f'LinkedIn Watcher initialized')
        self.logger.info(f'Session path: {self.session_path}')
        self.logger.info(f'Check interval: {check_interval}s')
        self.logger.info(f'Priority keywords: {self.keywords}')
    
    def _load_processed_notifications(self):
        """Load previously processed notification IDs from cache."""
        cache_file = self.logs / 'linkedin_processed.cache'
        if cache_file.exists():
            try:
                content = cache_file.read_text()
                self.processed_notifications = set(
                    line.strip() for line in content.split('\n') if line.strip()
                )
                self.logger.info(
                    f'Loaded {len(self.processed_notifications)} cached notifications'
                )
            except Exception as e:
                self.logger.warning(f'Could not load cache: {e}')
    
    def _save_processed_notifications(self):
        """Save processed notification IDs to cache."""
        cache_file = self.logs / 'linkedin_processed.cache'
        try:
            # Keep only last 500 notifications to prevent unbounded growth
            notif_list = list(self.processed_notifications)[-500:]
            cache_file.write_text('\n'.join(notif_list))
        except Exception as e:
            self.logger.warning(f'Could not save cache: {e}')
    
    def _hash_notification(self, notification_type: str, content: str, 
                           actor: str, timestamp: str) -> str:
        """Create a unique hash for a notification."""
        content_str = f"{notification_type}|{actor}|{content}|{timestamp}"
        return hashlib.md5(content_str.encode()).hexdigest()
    
    def _ensure_logged_in(self, page) -> bool:
        """Check if logged in to LinkedIn."""
        try:
            # Check if we're on feed page (logged in)
            page.wait_for_url('https://www.linkedin.com/feed*', timeout=10000)
            return True
        except PlaywrightTimeout:
            pass
        
        # Check if on login page
        if 'login' in page.url or 'checkpoint' in page.url:
            self.logger.warning('Not logged in to LinkedIn')
            return False
        
        return True
    
    def check_for_updates(self) -> List[Dict]:
        """
        Check LinkedIn for new notifications and messages.
        
        Returns:
            List of notification dictionaries
        """
        notifications = []
        
        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox'
                    ]
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn
                self.logger.debug('Navigating to LinkedIn...')
                page.goto('https://www.linkedin.com', timeout=60000)
                
                # Wait for feed to load (or login page if not authenticated)
                try:
                    page.wait_for_url('https://www.linkedin.com/feed*', timeout=30000)
                except PlaywrightTimeout:
                    self.logger.warning('LinkedIn not authenticated. Please login.')
                    self.logger.warning('Run: python setup_linkedin_auth.py')
                    
                    # Save screenshot for debugging
                    screenshot_path = self.logs / f'linkedin_error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    page.screenshot(path=str(screenshot_path))
                    self.logger.info(f'Error screenshot saved: {screenshot_path}')
                    
                    browser.close()
                    return []
                
                # Wait for page to fully load
                page.wait_for_timeout(3000)
                
                # Check for notifications bell
                if self.monitor_types.get('notifications', True):
                    try:
                        notif_notifications = self._check_notifications_bell(page)
                        notifications.extend(notif_notifications)
                        self.logger.debug(f'Found {len(notif_notifications)} notifications')
                    except Exception as e:
                        self.logger.debug(f'Error checking notifications bell: {e}')
                
                # Check for new messages
                if self.monitor_types.get('messages', True):
                    try:
                        notif_messages = self._check_messaging(page)
                        notifications.extend(notif_messages)
                        self.logger.debug(f'Found {len(notif_messages)} messages')
                    except Exception as e:
                        self.logger.debug(f'Error checking messaging: {e}')
                
                # Check for connection requests
                if self.monitor_types.get('connection_requests', True):
                    try:
                        notif_connections = self._check_connections(page)
                        notifications.extend(notif_connections)
                        self.logger.debug(f'Found {len(notif_connections)} connection updates')
                    except Exception as e:
                        self.logger.debug(f'Error checking connections: {e}')
                
                # Check for post engagement
                if self.monitor_types.get('post_engagement', True):
                    try:
                        notif_engagement = self._check_post_engagement(page)
                        notifications.extend(notif_engagement)
                        self.logger.debug(f'Found {len(notif_engagement)} engagement updates')
                    except Exception as e:
                        self.logger.debug(f'Error checking post engagement: {e}')
                
                browser.close()
                
        except Exception as e:
            self.logger.error(f'Error checking LinkedIn: {e}')
        
        return notifications
    
    def _check_notifications_bell(self, page) -> List[Dict]:
        """Check notification bell for new notifications."""
        notifications = []
        
        try:
            # Click on notifications bell
            bell_selectors = [
                '[aria-label="Notifications"]',
                '.global-nav__nav-link[href*="notifications"]',
                'a[href="/notifications"]'
            ]
            
            bell_clicked = False
            for selector in bell_selectors:
                try:
                    bell = page.query_selector(selector)
                    if bell:
                        bell.click()
                        bell_clicked = True
                        page.wait_for_timeout(2000)
                        break
                except Exception:
                    continue
            
            if not bell_clicked:
                return notifications
            
            # Find notification items
            notification_items = page.query_selector_all(
                '.notification-item, [class*="notification-card"]'
            )
            
            for item in notification_items[:10]:  # Limit to 10 most recent
                try:
                    # Extract notification details
                    actor_elem = item.query_selector('[class*="actor"]')
                    actor = actor_elem.inner_text() if actor_elem else 'Unknown'
                    
                    content_elem = item.query_selector('[class*="description"]')
                    content = content_elem.inner_text() if content_elem else ''
                    
                    time_elem = item.query_selector('[class*="time"]')
                    timestamp = time_elem.inner_text() if time_elem else datetime.now().isoformat()
                    
                    # Check if unread (has visual indicator)
                    is_unread = 'unread' in item.inner_html().lower() or \
                               'seen' not in item.inner_html().lower()
                    
                    if is_unread:
                        # Create unique hash
                        notif_hash = self._hash_notification(
                            'notification', content, actor, timestamp
                        )
                        
                        if notif_hash not in self.processed_notifications:
                            # Check for priority keywords
                            content_lower = content.lower()
                            matching_keywords = [
                                kw for kw in self.keywords if kw in content_lower
                            ]
                            
                            notifications.append({
                                'type': 'notification',
                                'actor': actor,
                                'content': content,
                                'timestamp': timestamp,
                                'keywords': matching_keywords,
                                'hash': notif_hash,
                                'priority': 'high' if matching_keywords else 'normal'
                            })
                except Exception as e:
                    self.logger.debug(f'Error processing notification: {e}')
                    continue
            
            # Navigate back to feed
            page.goto('https://www.linkedin.com/feed')
            page.wait_for_timeout(1000)
            
        except Exception as e:
            self.logger.debug(f'Error in notifications bell check: {e}')
        
        return notifications
    
    def _check_messaging(self, page) -> List[Dict]:
        """Check LinkedIn Messaging for new messages."""
        notifications = []
        
        try:
            # Navigate to messaging
            page.goto('https://www.linkedin.com/messaging', timeout=30000)
            page.wait_for_timeout(3000)
            
            # Find conversation items with unread messages
            conversation_selectors = [
                '[aria-label*="unread"]',
                '.msg-conversation-card--unread',
                '[class*="unread"]'
            ]
            
            unread_conversations = []
            for selector in conversation_selectors:
                try:
                    conversations = page.query_selector_all(selector)
                    if conversations:
                        unread_conversations = conversations
                        break
                except Exception:
                    continue
            
            for conv in unread_conversations[:5]:  # Limit to 5
                try:
                    # Extract conversation details
                    name_elem = conv.query_selector('[class*="name"]')
                    name = name_elem.inner_text() if name_elem else 'Unknown'
                    
                    message_elem = conv.query_selector('[class*="last-message"]')
                    message_text = message_elem.inner_text() if message_elem else ''
                    
                    time_elem = conv.query_selector('[class*="time"]')
                    timestamp = time_elem.get_attribute('title') or datetime.now().isoformat()
                    
                    # Create unique hash
                    msg_hash = self._hash_notification(
                        'message', message_text, name, timestamp
                    )
                    
                    if msg_hash not in self.processed_notifications:
                        # Check for priority keywords
                        message_lower = message_text.lower()
                        matching_keywords = [
                            kw for kw in self.keywords if kw in message_lower
                        ]
                        
                        notifications.append({
                            'type': 'message',
                            'from': name,
                            'message': message_text,
                            'timestamp': timestamp,
                            'keywords': matching_keywords,
                            'hash': msg_hash,
                            'priority': 'high' if matching_keywords else 'normal'
                        })
                except Exception as e:
                    self.logger.debug(f'Error processing message: {e}')
                    continue
            
            # Navigate back to feed
            page.goto('https://www.linkedin.com/feed')
            page.wait_for_timeout(1000)
            
        except Exception as e:
            self.logger.debug(f'Error in messaging check: {e}')
        
        return notifications
    
    def _check_connections(self, page) -> List[Dict]:
        """Check for new connection requests."""
        notifications = []
        
        try:
            # Navigate to connections page
            page.goto('https://www.linkedin.com/mynetwork', timeout=30000)
            page.wait_for_timeout(3000)
            
            # Look for connection request invitations
            invitation_selectors = [
                '[class*="invitation"]',
                '[class*="connection-request"]',
                '.mn-invitation-item'
            ]
            
            invitations = []
            for selector in invitation_selectors:
                try:
                    items = page.query_selector_all(selector)
                    if items:
                        invitations = items
                        break
                except Exception:
                    continue
            
            for invite in invitations[:5]:  # Limit to 5
                try:
                    # Extract invitation details
                    name_elem = invite.query_selector('[class*="name"]')
                    name = name_elem.inner_text() if name_elem else 'Unknown'
                    
                    title_elem = invite.query_selector('[class*="title"]')
                    title = title_elem.inner_text() if title_elem else ''
                    
                    timestamp = datetime.now().isoformat()
                    
                    # Create unique hash
                    conn_hash = self._hash_notification(
                        'connection', name, title, timestamp
                    )
                    
                    if conn_hash not in self.processed_notifications:
                        notifications.append({
                            'type': 'connection_request',
                            'from': name,
                            'title': title,
                            'timestamp': timestamp,
                            'keywords': ['connect'],
                            'hash': conn_hash,
                            'priority': 'normal'
                        })
                except Exception as e:
                    self.logger.debug(f'Error processing connection: {e}')
                    continue
            
            # Navigate back to feed
            page.goto('https://www.linkedin.com/feed')
            page.wait_for_timeout(1000)
            
        except Exception as e:
            self.logger.debug(f'Error in connections check: {e}')
        
        return notifications
    
    def _check_post_engagement(self, page) -> List[Dict]:
        """Check for post engagement (likes, comments)."""
        notifications = []
        
        try:
            # Navigate to notifications - posts & activity
            page.goto(
                'https://www.linkedin.com/notifications/all?sectionType=posts_and_activity',
                timeout=30000
            )
            page.wait_for_timeout(3000)
            
            # Find engagement notifications
            engagement_selectors = [
                '[class*="like"]',
                '[class*="comment"]',
                '[class*="celebration"]'
            ]
            
            engagement_items = []
            for selector in engagement_selectors:
                try:
                    items = page.query_selector_all(
                        f'[aria-label*="{selector}"]'
                    )
                    if items:
                        engagement_items.extend(items[:3])
                except Exception:
                    continue
            
            for item in engagement_items[:5]:  # Limit to 5
                try:
                    # Extract engagement details
                    content = item.inner_text()
                    
                    # Try to extract actor name
                    actor_elem = item.query_selector('[class*="actor"]')
                    actor = actor_elem.inner_text() if actor_elem else 'Someone'
                    
                    timestamp = datetime.now().isoformat()
                    
                    # Create unique hash
                    engage_hash = self._hash_notification(
                        'engagement', content, actor, timestamp
                    )
                    
                    if engage_hash not in self.processed_notifications:
                        # Determine engagement type
                        engagement_type = 'interaction'
                        if 'like' in content.lower():
                            engagement_type = 'like'
                        elif 'comment' in content.lower():
                            engagement_type = 'comment'
                        elif 'congrat' in content.lower():
                            engagement_type = 'celebration'
                        
                        notifications.append({
                            'type': 'post_engagement',
                            'engagement_type': engagement_type,
                            'actor': actor,
                            'content': content[:200],
                            'timestamp': timestamp,
                            'keywords': [],
                            'hash': engage_hash,
                            'priority': 'low'
                        })
                except Exception as e:
                    self.logger.debug(f'Error processing engagement: {e}')
                    continue
            
            # Navigate back to feed
            page.goto('https://www.linkedin.com/feed')
            page.wait_for_timeout(1000)
            
        except Exception as e:
            self.logger.debug(f'Error in engagement check: {e}')
        
        return notifications
    
    def create_action_file(self, notification: Dict) -> Path:
        """
        Create a markdown action file for a LinkedIn notification.
        
        Args:
            notification: Notification dictionary from check_for_updates
            
        Returns:
            Path to the created action file
        """
        # Mark as processed
        self.processed_notifications.add(notification['hash'])
        self._save_processed_notifications()
        
        # Create action file
        timestamp = datetime.now().isoformat()
        notif_type = notification.get('type', 'unknown')
        
        # Generate filename based on type
        if notif_type == 'message':
            safe_from = "".join(
                c for c in notification.get('from', 'Unknown') 
                if c.isalnum() or c in ' -_'
            )[:30]
            filename = f"LINKEDIN_MSG_{safe_from}_{timestamp[:10]}.md"
        elif notif_type == 'connection_request':
            safe_from = "".join(
                c for c in notification.get('from', 'Unknown') 
                if c.isalnum() or c in ' -_'
            )[:30]
            filename = f"LINKEDIN_CONNECT_{safe_from}_{timestamp[:10]}.md"
        elif notif_type == 'notification':
            filename = f"LINKEDIN_NOTIF_{timestamp[:10]}.md"
        else:
            filename = f"LINKEDIN_{notif_type.upper()}_{timestamp[:10]}.md"
        
        filepath = self.needs_action / filename
        
        # Build content based on notification type
        content = self._build_notification_content(notification, timestamp)
        
        filepath.write_text(content, encoding='utf-8')
        self.logger.info(
            f'Created action file for LinkedIn {notif_type}: {filepath.name}'
        )
        
        return filepath
    
    def _build_notification_content(self, notification: Dict, 
                                    timestamp: str) -> str:
        """Build markdown content for notification action file."""
        notif_type = notification.get('type', 'unknown')
        priority = notification.get('priority', 'normal')
        
        # Common header
        header = f'''---
type: linkedin_{notif_type}
received: {notification.get('timestamp', timestamp)}
processed_at: {timestamp}
priority: {priority}
status: pending
---

# LinkedIn {notif_type.replace('_', ' ').title()} Received

## Details
'''
        
        # Type-specific details
        if notif_type == 'message':
            details = f'''
- **From**: {notification.get('from', 'Unknown')}
- **Message**: {notification.get('message', '')}
- **Priority**: {priority}
'''
            suggested_actions = '''
## Suggested Actions
- [ ] Read the message carefully
- [ ] Draft a professional response
- [ ] Check sender's profile if unfamiliar
- [ ] Respond within 24 hours (best practice)

## Reply Draft
*Draft your LinkedIn message reply here...*
'''
        
        elif notif_type == 'connection_request':
            details = f'''
- **From**: {notification.get('from', 'Unknown')}
- **Title/Company**: {notification.get('title', 'Not specified')}
- **Priority**: {priority}
'''
            suggested_actions = '''
## Suggested Actions
- [ ] Review sender's profile
- [ ] Check mutual connections
- [ ] Accept if relevant to your network
- [ ] Send personalized acceptance message

## Acceptance Message Draft
*Draft a personalized connection acceptance message...*

Example:
"Hi [Name], thanks for connecting! I see we're both interested in [field]. 
Looking forward to staying in touch."
'''
        
        elif notif_type == 'notification':
            details = f'''
- **Actor**: {notification.get('actor', 'Unknown')}
- **Content**: {notification.get('content', '')}
- **Keywords**: {', '.join(notification.get('keywords', []))}
- **Priority**: {priority}
'''
            suggested_actions = '''
## Suggested Actions
- [ ] Review the notification
- [ ] Take action if needed (respond, engage, etc.)
- [ ] Archive after processing
'''
        
        elif notif_type == 'post_engagement':
            details = f'''
- **Actor**: {notification.get('actor', 'Someone')}
- **Engagement Type**: {notification.get('engagement_type', 'interaction')}
- **Content**: {notification.get('content', '')}
- **Priority**: {priority}
'''
            suggested_actions = '''
## Suggested Actions
- [ ] Review the engagement on your post
- [ ] Consider engaging back (like/comment)
- [ ] Build relationship with engager
'''
        
        else:
            details = f'''
- **Content**: {notification.get('content', '')}
- **Priority**: {priority}
'''
            suggested_actions = '''
## Suggested Actions
- [ ] Review and process
- [ ] Take appropriate action
'''
        
        # Keywords section (if any)
        keywords_section = ''
        if notification.get('keywords'):
            keywords_section = f'''
## Priority Keywords Detected
{', '.join(notification.get('keywords', []))}

⚠ This notification contains priority keywords and may require urgent attention.
'''
        
        # Footer
        footer = f'''
## Notes
*Add any additional context or notes here...*

---
*Generated by LinkedInWatcher v0.1 (Silver Tier)*
'''
        
        return header + details + suggested_actions + keywords_section + footer


def main():
    """Main entry point for running the LinkedIn watcher."""
    # Get vault path from environment or use default
    vault_path = os.getenv('AI_EMPLOYEE_VAULT')
    if not vault_path:
        vault_path = get_vault_path()
    
    # Get session path from environment
    session_path = os.getenv('LINKEDIN_SESSION_PATH')
    
    print(f"AI Employee - LinkedIn Watcher (Silver Tier)")
    print(f"Vault: {vault_path}")
    print(f"Session: {session_path or 'default (.linkedin_session)'}")
    print(f"Check interval: 300 seconds (5 minutes)")
    print(f"\n⚠ First run requires LinkedIn authentication")
    print(f"   Run: python setup_linkedin_auth.py")
    print(f"Press Ctrl+C to stop\n")
    
    watcher = LinkedInWatcher(
        vault_path=str(vault_path),
        session_path=session_path,
        check_interval=300  # 5 minutes
    )
    watcher.run()


if __name__ == '__main__':
    main()
