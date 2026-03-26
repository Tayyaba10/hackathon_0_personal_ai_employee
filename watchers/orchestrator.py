"""
Orchestrator - Master process for the AI Employee.

The orchestrator:
1. Monitors the Needs_Action folder for new items
2. Creates Plan.md files for Qwen Code to process
3. Manages Human-in-the-Loop (HITL) approval workflow
4. Updates the Dashboard.md with current status
5. Manages the flow of files between folders

Silver Tier: Enhanced with Plan.md creation and HITL workflow
"""
import json
import os
import subprocess
import shutil
import yaml
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.
    
    Coordinates between watchers, Qwen Code, and the vault file system.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 30):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            check_interval: How often to check for work (in seconds)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Define folders
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.logs = self.vault_path / 'Logs'
        self.accounting = self.vault_path / 'Accounting'
        self.briefings = self.vault_path / 'Briefings'
        self.in_progress = self.vault_path / 'In_Progress'
        
        # Ensure all folders exist
        for folder in [self.inbox, self.needs_action, self.done, self.plans,
                       self.pending_approval, self.approved, self.rejected,
                       self.logs, self.accounting, self.briefings, self.in_progress]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Dashboard file
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Approval thresholds (from Company Handbook)
        self.approval_thresholds = {
            'payment_auto': 50.0,      # Auto-approve under $50
            'payment_approval': 500.0, # Require approval over $500
            'email_bulk': 5,           # Bulk email threshold
        }
        
        self.logger.info(f'Orchestrator initialized (Silver Tier)')
        self.logger.info(f'Vault: {self.vault_path}')
    
    def _setup_logging(self):
        """Configure logging."""
        log_file = self.logs / f'orchestrator_{datetime.now().strftime("%Y-%m-%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding="utf-8"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('Orchestrator')
    
    def count_files(self, folder: Path) -> int:
        """Count files in a folder."""
        try:
            return len([f for f in folder.iterdir() if f.is_file()])
        except Exception:
            return 0
    
    def update_dashboard(self):
        """Update the Dashboard.md with current status."""
        if not self.dashboard.exists():
            self.logger.warning('Dashboard.md not found')
            return
        
        # Count items in each folder
        pending_count = self.count_files(self.needs_action)
        in_progress_count = self.count_files(self.in_progress)
        approval_count = self.count_files(self.pending_approval)
        done_count = self.count_files(self.done)
        rejected_count = self.count_files(self.rejected)
        
        # Read current dashboard
        content = self.dashboard.read_text()
        
        # Update status section
        timestamp = datetime.now().isoformat()
        
        status_lines = [
            f'last_updated: {timestamp}',
            'status: active',
            '---',
            '',
            '# AI Employee Dashboard',
            '',
            '## Quick Status',
            f'- **Pending Items**: {pending_count}',
            f'- **In Progress**: {in_progress_count}',
            f'- **Awaiting Approval**: {approval_count}',
            f'- **Completed Today**: {done_count}',
            f'- **Rejected**: {rejected_count}',
        ]
        
        # Find and replace the frontmatter and status section
        lines = content.split('\n')
        new_content = []
        in_frontmatter = False
        skip_until_section = False
        
        for i, line in enumerate(lines):
            if line.startswith('---') and not in_frontmatter:
                in_frontmatter = True
                new_content.extend(status_lines[:3])
                continue
            elif line.startswith('---') and in_frontmatter:
                in_frontmatter = False
                skip_until_section = True
                continue
            elif skip_until_section and line.startswith('##'):
                skip_until_section = False
                new_content.extend(status_lines[3:])
                new_content.append(line)
                continue
            elif skip_until_section:
                continue
            
            if not skip_until_section:
                new_content.append(line)
        
        self.dashboard.write_text('\n'.join(new_content))
        self.logger.debug('Dashboard updated')
    
    def get_pending_items(self) -> List[Path]:
        """Get list of pending action files."""
        items = []
        try:
            for f in self.needs_action.iterdir():
                if f.is_file() and f.suffix == '.md':
                    items.append(f)
        except Exception as e:
            self.logger.error(f'Error scanning Needs_Action: {e}')
        return items
    
    def create_plan(self, item_path: Path, item_content: str, 
                    action_type: str = 'general') -> Path:
        """
        Create a Plan.md file for an action item.
        
        Silver Tier: Creates structured plans with checkboxes for Qwen Code
        
        Args:
            item_path: Path to the action file
            item_content: Content of the action file
            action_type: Type of action (email, payment, file_drop, etc.)
            
        Returns:
            Path to the created plan file
        """
        timestamp = datetime.now().isoformat()
        plan_file = self.plans / f'PLAN_{item_path.stem}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        
        # Extract metadata from item content
        metadata = self._extract_metadata(item_content)
        
        # Determine if approval is needed
        requires_approval = self._check_requires_approval(action_type, metadata)
        
        plan_content = f'''---
created: {timestamp}
source: {item_path.name}
source_path: {item_path}
action_type: {action_type}
status: awaiting_processing
requires_approval: {requires_approval}
---

# Plan for Processing: {item_path.stem}

## Item Summary
{self._generate_summary(item_content, action_type)}

## Action Type
{action_type}

## Steps
1. [ ] Read and understand the action item
2. [ ] Check Company_Handbook.md for rules and guidelines
3. [ ] Identify required actions
4. [ ] Execute actions{self._get_approval_note(requires_approval)}
5. [ ] Update Dashboard.md
6. [ ] Move source file to /Done when complete

## Required Resources
- Company_Handbook.md: Rules and guidelines
- Business_Goals.md: Current objectives
- Dashboard.md: Current status

## Approval Required
{"**Yes** - See `/Pending_Approval/` for approval request" if requires_approval else "**No** - Can proceed automatically"}

## Notes
*Created by Orchestrator v0.2 (Silver Tier)*
'''
        
        plan_file.write_text(plan_content, encoding='utf-8')
        self.logger.info(f'Plan created: {plan_file.name}')
        
        return plan_file
    
    def _extract_metadata(self, content: str) -> Dict[str, Any]:
        """Extract YAML frontmatter metadata from content."""
        metadata = {}

        try:
            # Strip any leading whitespace/BOM
            content = content.lstrip()
            
            # Try to parse YAML frontmatter
            if content.startswith('---'):
                parts = content.split('---', 2)
                
                if len(parts) >= 2:
                    yaml_content = parts[1].strip()
                    
                    # Try to parse with yaml library first
                    try:
                        metadata = yaml.safe_load(yaml_content) or {}
                        if metadata and isinstance(metadata, dict):
                            return metadata
                    except Exception as yaml_err:
                        self.logger.debug(f'YAML parse error, using fallback: {yaml_err}')
                    
                    # Fallback: simple key-value parsing
                    for line in yaml_content.split('\n'):
                        line = line.strip()
                        if ':' in line and not line.startswith('#') and not line.startswith('-'):
                            key, _, value = line.partition(':')
                            key = key.strip()
                            value = value.strip().strip('"').strip("'")
                            if key and value:
                                metadata[key] = value
                        elif line.startswith('- ') and 'keywords' in str(metadata.get('', '')):
                            # Handle list items
                            if 'keywords' not in metadata:
                                metadata['keywords'] = []
                            metadata['keywords'].append(line[2:].strip())
                            
        except Exception as e:
            self.logger.error(f'Could not extract metadata: {e}')

        return metadata
    
    def _check_requires_approval(self, action_type: str, metadata: Dict) -> bool:
        """
        Check if an action requires human approval.

        Silver Tier: Implements approval thresholds from Company Handbook
        """
        if action_type == 'email':
            # All outgoing emails require approval (Silver Tier policy)
            return True

        elif action_type == 'whatsapp_message':
            # WhatsApp messages with priority keywords require approval for response
            return True

        elif action_type == 'payment':
            amount = float(metadata.get('amount', 0))
            if amount >= self.approval_thresholds['payment_auto']:
                return True

        elif action_type == 'linkedin_post':
            # All social media posts require approval
            return True

        elif action_type == 'approval_request':
            # Already an approval request
            return True

        return False
    
    def _generate_summary(self, content: str, action_type: str) -> str:
        """Generate a brief summary of the action item."""
        # Extract first meaningful line
        lines = [l.strip() for l in content.split('\n') if l.strip() and not l.startswith('---')]
        
        if lines:
            # Skip YAML frontmatter
            for line in lines:
                if line and not line.startswith('type:') and not line.startswith('status:'):
                    return line[:200]  # Truncate long lines
        
        return f"Action item of type: {action_type}"
    
    def _get_approval_note(self, requires_approval: bool) -> str:
        """Get approval-related step text."""
        if requires_approval:
            return " → Create approval request in /Pending_Approval"
        return ""
    
    def create_approval_request(self, item_path: Path, action_type: str,
                                details: Dict) -> Path:
        """
        Create an approval request file in Pending_Approval.
        
        Silver Tier: Enhanced HITL workflow
        
        Args:
            item_path: Path to the original action file
            action_type: Type of action requiring approval
            details: Dictionary of action details
            
        Returns:
            Path to the created approval request file
        """
        timestamp = datetime.now().isoformat()
        expiry = (datetime.now() + timedelta(days=1)).isoformat()  # 24 hour expiry
        
        # Generate filename
        safe_action = action_type.replace(' ', '_').upper()
        filename = f"APPROVAL_{safe_action}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = self.pending_approval / filename

        # For email, extract key fields for YAML
        yaml_fields = {
            'type': 'approval_request',
            'action': action_type,
            'created': timestamp,
            'expires': expiry,
            'status': 'pending',
            'source_file': item_path.name
        }
        
        # Add email-specific fields
        if action_type == 'email':
            # Extract clean email address (remove display name)
            to_raw = details.get('to', '')
            to_email = to_raw
            if '<' in to_raw and '>' in to_raw:
                # Extract email from "Name <email@domain.com>"
                to_email = to_raw.split('<')[1].split('>')[0].strip()
            
            yaml_fields['to'] = to_email
            yaml_fields['subject'] = details.get('subject', 'No Subject')
            yaml_fields['reply_draft'] = f"Hi {to_email},\n\nThank you for your email regarding '{details.get('subject','')}'. I have received your message and will get back to you shortly.\n\nBest regards,\nAI Employee"

        # Build YAML frontmatter
        yaml_lines = ['---']
        for key, value in yaml_fields.items():
            if isinstance(value, str) and ('<' in value or '>' in value or ':' in value):
                # Quote strings with special chars
                yaml_lines.append(f'{key}: "{value.replace(chr(34), chr(92)+chr(34))}"')
            else:
                yaml_lines.append(f'{key}: {value}')
        yaml_lines.append('---')
        yaml_frontmatter = '\n'.join(yaml_lines)

        # Build approval content
        content = f'''{yaml_frontmatter}

# Approval Request: {action_type.replace('_', ' ').title()}

## Details
{self._format_approval_details(details)}

## Instructions

### To Approve
1. Review the details above carefully
2. **Edit the reply_draft field above with your response**
3. Move this file to `/Approved` folder
4. The AI Employee will send the email

### To Reject
1. Move this file to `/Rejected` folder
2. Optionally add a reason for rejection

### To Request Changes
1. Edit this file with your changes
2. Move back to `/Needs_Action` for reprocessing

## Security Note
This approval expires at: {expiry}

---
*Generated by Orchestrator v0.2 (Silver Tier)*
'''

        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f'Approval request created: {filepath.name}')
        
        return filepath
    
    def _format_approval_details(self, details: Dict) -> str:
        """Format approval details as markdown."""
        lines = []
        for key, value in details.items():
            formatted_key = key.replace('_', ' ').title()
            if isinstance(value, (dict, list)):
                lines.append(f"- **{formatted_key}**: `{value}`")
            else:
                lines.append(f"- **{formatted_key}**: {value}")
        return '\n'.join(lines)
    
    def process_item(self, item_path: Path) -> bool:
        """
        Process a single item - create plan and trigger Qwen Code.
        
        Silver Tier: Creates Plan.md for Qwen Code processing
        
        Args:
            item_path: Path to the action file
            
        Returns:
            True if processing was successful
        """
        self.logger.info(f'Processing: {item_path.name}')
        
        # Read the action file
        try:
            content = item_path.read_text()
        except Exception as e:
            self.logger.error(f'Error reading {item_path.name}: {e}')
            return False
        
        # Extract metadata to determine action type
        metadata = self._extract_metadata(content)
        action_type = metadata.get('type', 'general')
        
        # Move to In_Progress to prevent double-processing
        try:
            in_progress_path = self.in_progress / f'processing_{item_path.name}'
            shutil.move(str(item_path), str(in_progress_path))
            self.logger.debug(f'Moved to In_Progress: {in_progress_path.name}')
        except Exception as e:
            self.logger.warning(f'Could not move to In_Progress: {e}')
            in_progress_path = item_path
        
        # Create plan file
        plan_path = self.create_plan(in_progress_path, content, action_type)

        # Check if approval is needed
        requires_approval = self._check_requires_approval(action_type, metadata)
        
        # DEBUG: Log what we found
        self.logger.info(f'Action type: {action_type}')
        self.logger.info(f'Metadata: {metadata}')
        self.logger.info(f'Requires approval: {requires_approval}')

        if requires_approval:
            # Create approval request with full details based on action type
            if action_type == 'email':
                approval_details = {
                    'action': 'email_reply',
                    'to': metadata.get('from', 'Unknown'),
                    'subject': f"Re: {metadata.get('subject', 'No Subject')}",
                    'original_email': item_path.name,
                    'reason': 'Email response requires human approval'
                }
            elif action_type == 'whatsapp_message':
                approval_details = {
                    'action': 'whatsapp_reply',
                    'to': metadata.get('from', 'Unknown'),
                    'message': metadata.get('message', 'Reply needed'),
                    'keywords': metadata.get('keywords', []),
                    'original_file': item_path.name,
                    'reason': 'WhatsApp message with priority keywords requires approval'
                }
            else:
                approval_details = metadata

            approval_path = self.create_approval_request(
                in_progress_path,
                action_type,
                approval_details
            )
            self.logger.info(f'Approval request created: {approval_path.name}')
        else:
            self.logger.warning(f'No approval required for {action_type}')
        
        # Log for Qwen Code to process
        self.logger.info(f'Plan created: {plan_path.name}')
        self.logger.info(f'Ready for Qwen Code processing')
        
        return True
    
    def check_approved_items(self) -> List[Path]:
        """Check for approved items ready for action."""
        items = []
        try:
            for f in self.pending_approval.iterdir():
                if f.is_file() and f.suffix == '.md':
                    # Check if file was moved to Approved by human
                    # (This is handled by file system monitoring)
                    pass
        except Exception as e:
            self.logger.error(f'Error scanning Pending_Approval: {e}')
        
        # Also check Approved folder for items ready to execute
        try:
            for f in self.approved.iterdir():
                if f.is_file() and f.suffix == '.md':
                    items.append(f)
        except Exception as e:
            self.logger.error(f'Error scanning Approved: {e}')
        
        return items
    
    def process_approved(self, item_path: Path) -> bool:
        """
        Process an approved item (execute the action).

        Args:
            item_path: Path to the approved action file

        Returns:
            True if processing was successful
        """
        self.logger.info(f'Processing approved item: {item_path.name}')

        # Read the approved file
        try:
            content = item_path.read_text()
            metadata = self._extract_metadata(content)
        except Exception as e:
            self.logger.error(f'Error reading {item_path.name}: {e}')
            return False

        action_type = metadata.get('action', metadata.get('type', 'unknown'))
        self.logger.info(f'Approved action type: {action_type}')

        # Execute based on action type
        if action_type in ['email_reply', 'email_send', 'email']:
            # Send email via MCP server
            self._send_email_via_mcp(metadata, content)
        elif action_type == 'linkedin_post':
            # Post to LinkedIn (would call LinkedIn MCP)
            self.logger.info('LinkedIn posting not yet implemented')
        else:
            self.logger.info(f'No automated action for: {action_type}')

        # Log the approval execution
        self._log_action('approval_executed', {
            'file': item_path.name,
            'action_type': action_type,
            'timestamp': datetime.now().isoformat()
        })

        # Move to Done after processing
        try:
            dest = self.done / item_path.name
            shutil.move(str(item_path), str(dest))
            self.logger.info(f'Moved to Done: {dest.name}')
        except Exception as e:
            self.logger.error(f'Error moving file: {e}')
            return False

        return True

    def _send_email_via_mcp(self, metadata: Dict, full_content: str = "") -> bool:
        """
        Send email using Email MCP server.

        Args:
            metadata: Email details from approval file
            full_content: Full file content to extract reply draft

        Returns:
            True if email was sent successfully
        """
        try:
            import requests
            import json

            # Get email details - extract clean email address
            to_raw = metadata.get('to', '')
            to_email = to_raw
            if '<' in to_raw and '>' in to_raw:
                # Extract email from "Name <email@domain.com>"
                to_email = to_raw.split('<')[1].split('>')[0].strip()
            
            subject = metadata.get('subject', 'No Subject')
            
            # Try to extract reply draft from various fields
            body = metadata.get('reply_draft'),
            if isinstance(body, (list, tuple)):
                body = body[0]
                #   metadata.get('body', 
                #   metadata.get('email_body', 'Thank you for your email.')))
            if not body:
                body = f"""
            Hello,

            Thank you for your email.

            We have received your message and will respond shortly.

            Best regards,
            AI Employee
            """
            # If body is still default, try to extract from content
            if body == 'Thank you for your email.' and full_content:
                # Look for "Reply Draft" section in the content
                if '## Reply Draft' in full_content:
                    draft_section = full_content.split('## Reply Draft')[1]
                    # Get text between the header and the next section or end
                    body = draft_section.split('##')[0].split('---')[0].strip()
                    # Remove markdown artifacts
                    body = body.replace('*Draft your reply here...*', '').strip()
                    if not body:
                        body = 'Thank you for your email. Best regards.'

            # Call Email MCP server
            mcp_url = 'http://localhost:8809/call'
            payload = {
                'tool': 'email_send',
                'arguments': {
                    'to': to_email,
                    'subject': subject,
                    'body': body
                }
            }

            self.logger.info(f'Sending email to {to_email} via MCP server...')
            self.logger.info(f'Email subject: {subject}')
            self.logger.info(f'Email body: {body[:100]}...')
            
            response = requests.post(mcp_url, json=payload, timeout=30)

            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    self.logger.info(f'Email sent successfully to {to_email}')
                    self._log_action('email_sent', {
                        'to': to_email,
                        'subject': subject,
                        'message_id': result.get('messageId', 'unknown')
                    })
                    return True
                else:
                    self.logger.error(f'Email MCP returned error: {result}')
                    return False
            else:
                self.logger.error(f'Email MCP server error: {response.status_code}')
                # Try to get error details
                try:
                    error_detail = response.json()
                    self.logger.error(f'MCP error details: {error_detail}')
                except:
                    self.logger.error(f'MCP error response: {response.text[:200]}')
                return False

        except Exception as e:
            self.logger.error(f'Failed to send email via MCP: {e}')
            import traceback
            self.logger.error(traceback.format_exc())
            return False
    
    def _log_action(self, action_type: str, details: Dict):
        """Log an action to the audit log."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            **details
        }
        
        log_file = self.logs / f'audit_{datetime.now().strftime("%Y-%m-%d")}.json'
        
        # Append to log file
        try:
            if log_file.exists():
                content = log_file.read_text()
                logs = json.loads(content) if content else []
            else:
                logs = []
            logs.append(log_entry)
            log_file.write_text(json.dumps(logs, indent=2))
        except Exception as e:
            self.logger.error(f'Error writing audit log: {e}')
    
    def run(self):
        """
        Main run loop - continuously monitors and processes items.
        """
        self.logger.info('Starting Orchestrator (Silver Tier)')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        
        try:
            while True:
                # Update dashboard
                self.update_dashboard()
                
                # Check for pending items
                pending = self.get_pending_items()
                if pending:
                    self.logger.info(f'Found {len(pending)} pending item(s)')
                    for item in pending:
                        self.process_item(item)
                
                # Check for approved items
                approved = self.check_approved_items()
                if approved:
                    self.logger.info(f'Found {len(approved)} approved item(s)')
                    for item in approved:
                        self.process_approved(item)
                
                # Wait before next check
                import time
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise


def main():
    """Main entry point for running the orchestrator."""
    vault_path = os.getenv('AI_EMPLOYEE_VAULT')
    if not vault_path:
        from base_watcher import get_vault_path
        vault_path = get_vault_path()
    
    print(f"AI Employee - Orchestrator (Silver Tier)")
    print(f"Vault: {vault_path}")
    print(f"Features: Plan.md creation, HITL approval workflow")
    print(f"Press Ctrl+C to stop\n")
    
    orchestrator = Orchestrator(
        vault_path=str(vault_path),
        check_interval=30
    )
    orchestrator.run()


if __name__ == '__main__':
    main()
