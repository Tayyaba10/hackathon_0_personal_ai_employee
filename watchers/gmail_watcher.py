"""
Gmail Watcher - Monitors Gmail for new important messages.

This watcher monitors your Gmail inbox for new unread messages and creates
action files in the Needs_Action folder for Qwen Code to process.

Silver Tier Deliverable: Gmail monitoring watcher
"""

import os
import base64
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Set

from base_watcher import BaseWatcher, get_vault_path

# Try to import Google libraries
try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from google.auth.transport.requests import Request
except ImportError:
    print("Installing Gmail API dependencies...")
    import subprocess
    subprocess.check_call(["pip", "install", 
                          "google-api-python-client", 
                          "google-auth-httplib2", 
                          "google-auth-oauthlib"])
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from google.auth.transport.requests import Request


class GmailWatcher(BaseWatcher):
    """
    Watches Gmail inbox for new unread messages and creates action files.
    
    Usage:
        watcher = GmailWatcher(vault_path='/path/to/vault')
        watcher.run()
    """
    
    def __init__(self, vault_path: str, credentials_dir: Optional[str] = None,
                 check_interval: int = 120, keywords: Optional[List[str]] = None):
        """
        Initialize the Gmail watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            credentials_dir: Path to Gmail credentials folder (default: project root or email-mcp/scripts)
            check_interval: How often to check for new emails (in seconds)
            keywords: Keywords to prioritize (default: urgent, asap, invoice, payment)
        """
        super().__init__(vault_path, check_interval)
        
        # Find credentials - check multiple locations
        if credentials_dir:
            self.creds_dir = Path(credentials_dir)
        else:
            # First check project root for credentials.json
            project_root = Path(__file__).parent.parent
            if (project_root / 'credentials.json').exists():
                self.creds_dir = project_root
                self.logger.info(f'Using credentials from project root: {self.creds_dir}')
            else:
                # Default to email-mcp skill directory
                self.creds_dir = project_root / '.qwen' / 'skills' / 'email-mcp' / 'scripts'
                self.logger.info(f'Using credentials from email-mcp skill: {self.creds_dir}')
        
        self.token_file = self.creds_dir / 'token.json'
        self.credentials_file = self.creds_dir / 'credentials.json'
        
        # Keywords to prioritize
        self.keywords = keywords or ['urgent', 'asap', 'invoice', 'payment', 'help', 'important']
        
        # Track processed message IDs
        self.processed_ids: Set[str] = set()
        self._load_processed_ids()
        
        # Initialize Gmail service
        self.service = None
        self._initialize_service()
        
        self.logger.info(f'Monitoring Gmail (check interval: {check_interval}s)')
        self.logger.info(f'Priority keywords: {self.keywords}')
    
    def _load_processed_ids(self):
        """Load previously processed message IDs from cache."""
        cache_file = self.logs / 'gmail_processed.cache'
        if cache_file.exists():
            try:
                content = cache_file.read_text()
                self.processed_ids = set(line.strip() for line in content.split('\n') if line.strip())
                self.logger.info(f'Loaded {len(self.processed_ids)} cached message IDs')
            except Exception as e:
                self.logger.warning(f'Could not load cache: {e}')
    
    def _save_processed_ids(self):
        """Save processed message IDs to cache."""
        cache_file = self.logs / 'gmail_processed.cache'
        try:
            # Keep only last 1000 IDs to prevent unbounded growth
            ids_list = list(self.processed_ids)[-1000:]
            cache_file.write_text('\n'.join(ids_list))
        except Exception as e:
            self.logger.warning(f'Could not save cache: {e}')
    
    def _initialize_service(self):
        """Initialize Gmail API service."""
        try:
            if not self.token_file.exists():
                self.logger.error(f'Gmail token not found at {self.token_file}')
                self.logger.error('Run: python .qwen/skills/email-mcp/scripts/authorize.py')
                return False
            
            creds = Credentials.from_authorized_user_file(str(self.token_file), [
                'https://www.googleapis.com/auth/gmail.readonly',
                'https://www.googleapis.com/auth/gmail.modify'
            ])
            
            # Refresh if expired
            if not creds.valid:
                if creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                    with open(self.token_file, 'w') as f:
                        f.write(creds.to_json())
                else:
                    self.logger.error('Invalid credentials. Re-run authorize.py')
                    return False
            
            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info('Gmail service initialized')
            return True
            
        except Exception as e:
            self.logger.error(f'Failed to initialize Gmail service: {e}')
            return False
    
    def check_for_updates(self) -> List[Dict]:
        """
        Check Gmail for new unread messages.
        
        Returns:
            List of message dictionaries
        """
        if not self.service:
            self._initialize_service()
            return []
        
        try:
            # Search for unread messages
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=20
            ).execute()
            
            messages = results.get('messages', [])
            
            # Filter out already processed
            new_messages = []
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    new_messages.append(msg)
            
            return new_messages
            
        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
            return []
    
    def _get_message_details(self, message_id: str) -> Dict:
        """Get full message details."""
        message = self.service.users().messages().get(
            userId='me',
            id=message_id,
            format='full'
        ).execute()
        
        # Extract headers
        headers = message['payload']['headers']
        header_dict = {h['name']: h['value'] for h in headers}
        
        # Extract body
        body = ''
        snippet = message.get('snippet', '')
        
        if 'parts' in message['payload']:
            for part in message['payload']['parts']:
                if part['mimeType'] == 'text/plain' and 'data' in part['body']:
                    body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='replace')
                    break
                elif part['mimeType'] == 'text/html' and 'data' in part['body']:
                    body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='replace')
                    break
        elif 'body' in message['payload'] and 'data' in message['payload']['body']:
            body = base64.urlsafe_b64decode(message['payload']['body']['data']).decode('utf-8', errors='replace')
        
        # Check for attachments
        has_attachments = False
        if 'parts' in message['payload']:
            for part in message['payload']['parts']:
                if part.get('filename'):
                    has_attachments = True
                    break
        
        # Determine priority
        subject = header_dict.get('Subject', '').lower()
        from_email = header_dict.get('From', '').lower()
        priority = 'normal'
        
        for keyword in self.keywords:
            if keyword in subject or keyword in body.lower() or keyword in from_email:
                priority = 'high'
                break
        
        return {
            'id': message['id'],
            'threadId': message.get('threadId'),
            'from': header_dict.get('From', 'Unknown'),
            'to': header_dict.get('To', ''),
            'subject': header_dict.get('Subject', 'No Subject'),
            'date': header_dict.get('Date', ''),
            'snippet': snippet,
            'body': body[:2000] if body else snippet,  # Truncate long bodies
            'has_attachments': has_attachments,
            'priority': priority,
            'labels': message.get('labelIds', [])
        }
    
    def create_action_file(self, message) -> Path:
        """
        Create a markdown action file for an email.
        
        Args:
            message: Message dict from check_for_updates
            
        Returns:
            Path to the created action file
        """
        # Get full message details
        details = self._get_message_details(message['id'])
        
        # Mark as processed
        self.processed_ids.add(message['id'])
        self._save_processed_ids()
        
        # Mark as read in Gmail (optional - can be disabled)
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message['id'],
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
        except Exception as e:
            self.logger.warning(f'Could not mark message as read: {e}')
        
        # Create action file
        timestamp = datetime.now().isoformat()
        safe_subject = "".join(c for c in details['subject'] if c.isalnum() or c in ' -_')[:50]
        safe_from = "".join(c for c in details['from'] if c.isalnum() or c in ' @.')[:30]
        
        filename = f"EMAIL_{safe_subject}_{safe_from}_{timestamp[:10]}.md"
        filepath = self.needs_action / filename
        
        # Determine suggested actions based on content
        suggested_actions = []
        
        if details['priority'] == 'high':
            suggested_actions.append('- [ ] Respond urgently (high priority)')
        
        if 'invoice' in details['subject'].lower() or 'payment' in details['subject'].lower():
            suggested_actions.append('- [ ] Process payment/invoice')
            suggested_actions.append('- [ ] Check accounting records')
        
        if details['has_attachments']:
            suggested_actions.append('- [ ] Review attachments')
        
        if not suggested_actions:
            suggested_actions.append('- [ ] Read and respond if needed')
        
        suggested_actions.append('- [ ] Archive after processing')
        
        content = f'''---
type: email
from: "{details['from'].replace('"', '\\"')}"
to: "{details['to'].replace('"', '\\"')}"
subject: "{details['subject'].replace('"', '\\"')}"
received: "{details['date']}"
processed_at: "{timestamp}"
priority: "{details['priority']}"
status: pending
gmail_id: "{details['id']}"
gmail_thread: "{details['threadId']}"
has_attachments: {details['has_attachments']}
---

# Email Received

## Header Information
- **From**: {details['from']}
- **To**: {details['to']}
- **Subject**: {details['subject']}
- **Date**: {details['date']}
- **Priority**: {details['priority']}

## Email Content
{details['body']}

## Suggested Actions
{chr(10).join(suggested_actions)}

## Reply Draft
*Draft your reply here...*

---
*Generated by GmailWatcher v0.1 (Silver Tier)*
'''
        
        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f'Created action file for email: {details["subject"][:50]}')
        
        return filepath


def main():
    """Main entry point for running the Gmail watcher."""
    # Get vault path from environment or use default
    vault_path = os.getenv('AI_EMPLOYEE_VAULT')
    if not vault_path:
        vault_path = get_vault_path()
    
    # Get credentials directory
    creds_dir = os.getenv('GMAIL_CREDENTIALS_DIR')
    
    print(f"AI Employee - Gmail Watcher (Silver Tier)")
    print(f"Vault: {vault_path}")
    print(f"Credentials: {creds_dir or 'default (email-mcp skill)'}")
    print(f"Press Ctrl+C to stop\n")
    
    watcher = GmailWatcher(
        vault_path=str(vault_path),
        credentials_dir=creds_dir,
        check_interval=120
    )
    watcher.run()


if __name__ == '__main__':
    main()
