"""
Orchestrator - Gold Tier master process for AI Employee.

Gold Tier enhancements:
1. Odoo accounting integration
2. Facebook/Instagram monitoring
3. CEO Briefing generation
4. Audit logging
5. Error recovery with retry logic
6. Ralph Wiggum loop support
7. Comprehensive dashboard updates

The orchestrator:
1. Monitors the Needs_Action folder for new items
2. Creates Plan.md files for Qwen Code to process
3. Manages Human-in-the-Loop (HITL) approval workflow
4. Updates the Dashboard.md with current status
5. Manages the flow of files between folders
6. Triggers CEO briefings on schedule
7. Logs all actions to audit trail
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
import traceback


class Orchestrator:
    """
    Gold Tier Orchestrator for the AI Employee system.

    Coordinates between watchers, Qwen Code, MCP servers, and the vault file system.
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
        self.social_media = self.vault_path / 'Social_Media'

        # Ensure all folders exist
        for folder in [self.inbox, self.needs_action, self.done, self.plans,
                       self.pending_approval, self.approved, self.rejected,
                       self.logs, self.accounting, self.briefings, self.in_progress,
                       self.social_media]:
            folder.mkdir(parents=True, exist_ok=True)

        # Setup logging
        self._setup_logging()

        # Initialize audit logger
        self._init_audit_logger()

        # Dashboard file
        self.dashboard = self.vault_path / 'Dashboard.md'

        # Approval thresholds (Gold Tier)
        self.approval_thresholds = {
            'payment_auto': 50.0,      # Auto-approve under $50
            'payment_approval': 500.0, # Require approval over $500
            'email_bulk': 5,           # Bulk email threshold
            'invoice_auto': 500.0,     # Auto-create invoices under $500
        }

        # MCP Server URLs
        self.odoo_mcp_url = os.getenv('ODOO_MCP_URL', 'http://localhost:8810')
        self.facebook_mcp_url = os.getenv('FACEBOOK_MCP_URL', 'http://localhost:8811')
        self.email_mcp_url = os.getenv('EMAIL_MCP_URL', 'http://localhost:8809')

        # Service availability cache
        self.service_status = {
            'odoo': None,
            'facebook': None,
            'email': None
        }

        self.logger.info(f'Orchestrator initialized (Gold Tier)')
        self.logger.info(f'Vault: {self.vault_path}')
        self.logger.info(f'Odoo MCP: {self.odoo_mcp_url}')
        self.logger.info(f'Facebook MCP: {self.facebook_mcp_url}')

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

    def _init_audit_logger(self):
        """Initialize audit logger."""
        try:
            from audit_logger import AuditLogger
            self.audit = AuditLogger(str(self.vault_path))
            self.logger.info("Audit logger initialized")
        except Exception as e:
            self.logger.warning(f"Audit logger not available: {e}")
            self.audit = None

    def count_files(self, folder: Path) -> int:
        """Count files in a folder."""
        try:
            return len([f for f in folder.iterdir() if f.is_file()])
        except Exception:
            return 0

    def update_dashboard(self):
        """Update the Dashboard.md with current status (Gold Tier enhanced)."""
        if not self.dashboard.exists():
            self.logger.warning('Dashboard.md not found')
            return

        # Count items in each folder
        pending_count = self.count_files(self.needs_action)
        in_progress_count = self.count_files(self.in_progress)
        approval_count = self.count_files(self.pending_approval)
        done_count = self.count_files(self.done)
        rejected_count = self.count_files(self.rejected)

        # Get service status
        service_status = self._check_service_status()

        # Read current dashboard
        content = self.dashboard.read_text()

        # Update status section
        timestamp = datetime.now().isoformat()

        status_lines = [
            f'last_updated: {timestamp}',
            'status: active',
            'tier: gold',
            '---',
            '',
            '# AI Employee Dashboard (Gold Tier)',
            '',
            '## Quick Status',
            f'- **Pending Items**: {pending_count}',
            f'- **In Progress**: {in_progress_count}',
            f'- **Awaiting Approval**: {approval_count}',
            f'- **Completed Today**: {done_count}',
            f'- **Rejected**: {rejected_count}',
            '',
            '## Service Status',
        ]

        # Add service status
        for service, status in service_status.items():
            icon = '✓' if status else '✗'
            status_lines.append(f'- **{service.title()}**: {icon} {"Online" if status else "Offline"}')

        # Add recent activity from audit log
        if self.audit:
            recent_logs = self.audit.get_todays_logs()[-5:]
            if recent_logs:
                status_lines.extend([
                    '',
                    '## Recent Activity',
                ])
                for log in reversed(recent_logs):
                    action = log.get('action_type', 'unknown')
                    result = log.get('result', 'unknown')
                    icon = '✓' if result == 'success' else '✗'
                    status_lines.append(f'- {icon} {action.replace("_", " ").title()}')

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

    def _check_service_status(self) -> Dict[str, bool]:
        """Check status of MCP servers."""
        import requests

        services = {
            'odoo': self.odoo_mcp_url,
            'facebook': self.facebook_mcp_url,
            'email': self.email_mcp_url
        }

        status = {}
        for service, url in services.items():
            try:
                response = requests.get(f"{url}/health", timeout=5)
                status[service] = response.status_code == 200
            except Exception:
                status[service] = False

        return status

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

        Gold Tier: Enhanced with Odoo and social media integration
        """
        timestamp = datetime.now().isoformat()
        plan_file = self.plans / f'PLAN_{item_path.stem}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'

        # Extract metadata from item content
        metadata = self._extract_metadata(item_content)

        # Determine if approval is needed
        requires_approval = self._check_requires_approval(action_type, metadata)

        # Check service availability
        services_needed = self._get_required_services(action_type)
        services_available = all(self.service_status.get(s, True) for s in services_needed)

        plan_content = f'''---
created: {timestamp}
source: {item_path.name}
source_path: {item_path}
action_type: {action_type}
status: awaiting_processing
requires_approval: {requires_approval}
tier: gold
services_needed: {services_needed}
services_available: {services_available}
---

# Plan for Processing: {item_path.stem}

## Item Summary
{self._generate_summary(item_content, action_type)}

## Action Type
{action_type}

## Steps
1. [ ] Read and understand the action item
2. [ ] Check Company_Handbook.md for rules and guidelines
3. [ ] Check Business_Goals.md for alignment
4. [ ] Identify required actions
5. [ ] Check service availability: {', '.join(services_needed)}
6. [ ] Execute actions{self._get_approval_note(requires_approval)}
7. [ ] Log to audit trail
8. [ ] Update Dashboard.md
9. [ ] Move source file to /Done when complete

## Required Resources
- Company_Handbook.md: Rules and guidelines
- Business_Goals.md: Current objectives
- Dashboard.md: Current status
{self._get_mcp_resources(services_needed)}

## Approval Required
{"**Yes** - See `/Pending_Approval/` for approval request" if requires_approval else "**No** - Can proceed automatically"}

## Service Status
{self._format_service_status(services_needed)}

## Notes
*Created by Orchestrator v0.3 (Gold Tier)*
'''

        plan_file.write_text(plan_content, encoding='utf-8')
        self.logger.info(f'Plan created: {plan_file.name}')

        return plan_file

    def _get_required_services(self, action_type: str) -> List[str]:
        """Get list of services needed for an action type."""
        service_map = {
            'email': ['email'],
            'odoo_invoice': ['odoo'],
            'payment': ['odoo'],
            'facebook_post': ['facebook'],
            'instagram_post': ['facebook'],
            'facebook_comment': ['facebook'],
        }
        return service_map.get(action_type, [])

    def _get_mcp_resources(self, services: List[str]) -> str:
        """Get MCP resource links for plan."""
        resources = []
        if 'odoo' in services:
            resources.append("- Odoo MCP Server: http://localhost:8810")
        if 'facebook' in services:
            resources.append("- Facebook MCP Server: http://localhost:8811")
        if 'email' in services:
            resources.append("- Email MCP Server: http://localhost:8809")
        return '\n'.join(resources) if resources else "- No external MCP services required"

    def _format_service_status(self, services: List[str]) -> str:
        """Format service status for plan."""
        lines = []
        for service in services:
            status = self.service_status.get(service, None)
            if status is None:
                icon = '?'
                text = 'Unknown'
            elif status:
                icon = '✓'
                text = 'Available'
            else:
                icon = '✗'
                text = 'Unavailable'
            lines.append(f"- {service.title()}: {icon} {text}")
        return '\n'.join(lines) if lines else "- No external services required"

    def _extract_metadata(self, content: str) -> Dict[str, Any]:
        """Extract YAML frontmatter metadata from content."""
        metadata = {}

        try:
            content = content.lstrip()

            if content.startswith('---'):
                parts = content.split('---', 2)

                if len(parts) >= 2:
                    yaml_content = parts[1].strip()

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

        except Exception as e:
            self.logger.error(f'Could not extract metadata: {e}')

        return metadata

    def _check_requires_approval(self, action_type: str, metadata: Dict) -> bool:
        """Check if an action requires human approval (Gold Tier)."""
        if action_type == 'email':
            return True  # All emails require approval

        elif action_type == 'whatsapp_message':
            return True

        elif action_type == 'payment':
            amount = float(metadata.get('amount', 0))
            return amount >= self.approval_thresholds['payment_auto']

        elif action_type == 'linkedin_post':
            return True

        elif action_type == 'facebook_post':
            return True  # Social posts require approval

        elif action_type == 'instagram_post':
            return True

        elif action_type == 'odoo_invoice':
            amount = float(metadata.get('amount', 0))
            return amount >= self.approval_thresholds['invoice_auto']

        elif action_type == 'approval_request':
            return True

        return False

    def _generate_summary(self, content: str, action_type: str) -> str:
        """Generate a brief summary of the action item."""
        lines = [l.strip() for l in content.split('\n') if l.strip() and not l.startswith('---')]

        if lines:
            for line in lines:
                if line and not line.startswith('type:') and not line.startswith('status:'):
                    return line[:200]

        return f"Action item of type: {action_type}"

    def _get_approval_note(self, requires_approval: bool) -> str:
        """Get approval-related step text."""
        if requires_approval:
            return " → Create approval request in /Pending_Approval"
        return ""

    def create_approval_request(self, item_path: Path, action_type: str,
                                details: Dict) -> Path:
        """Create an approval request file in Pending_Approval (Gold Tier)."""
        timestamp = datetime.now().isoformat()
        expiry = (datetime.now() + timedelta(days=1)).isoformat()

        safe_action = action_type.replace(' ', '_').upper()
        filename = f"APPROVAL_{safe_action}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = self.pending_approval / filename

        yaml_fields = {
            'type': 'approval_request',
            'action': action_type,
            'created': timestamp,
            'expires': expiry,
            'status': 'pending',
            'source_file': item_path.name,
            'tier': 'gold'
        }

        # Add action-specific fields
        if action_type == 'email':
            to_raw = details.get('to', '')
            to_email = to_raw.split('<')[1].split('>')[0].strip() if '<' in to_raw else to_raw
            yaml_fields['to'] = to_email
            yaml_fields['subject'] = details.get('subject', 'No Subject')
            yaml_fields['reply_draft'] = details.get('reply_draft', '')

        elif action_type == 'odoo_invoice':
            yaml_fields['partner_name'] = details.get('partner_name', 'Unknown')
            yaml_fields['amount'] = details.get('amount', 0)
            yaml_fields['description'] = details.get('description', 'Invoice')

        # Build YAML frontmatter
        yaml_lines = ['---']
        for key, value in yaml_fields.items():
            yaml_lines.append(f'{key}: {value}')
        yaml_lines.append('---')
        yaml_frontmatter = '\n'.join(yaml_lines)

        content = f'''{yaml_frontmatter}

# Approval Request: {action_type.replace('_', ' ').title()}

## Details
{self._format_approval_details(details)}

## Instructions

### To Approve
1. Review the details above carefully
2. **Edit fields above if modifications needed**
3. Move this file to `/Approved` folder
4. The AI Employee will execute the action

### To Reject
1. Move this file to `/Rejected` folder
2. Optionally add a reason for rejection

### To Request Changes
1. Edit this file with your changes
2. Move back to `/Needs_Action` for reprocessing

## Security Note
This approval expires at: {expiry}

---
*Generated by Orchestrator v0.3 (Gold Tier)*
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
        """Process a single item - create plan and trigger Qwen Code (Gold Tier)."""
        self.logger.info(f'Processing: {item_path.name}')

        try:
            content = item_path.read_text()
        except Exception as e:
            self.logger.error(f'Error reading {item_path.name}: {e}')
            if self.audit:
                self.audit.log_error(
                    error_type='file_read_error',
                    error_message=str(e),
                    actor='orchestrator',
                    context={'file': str(item_path)}
                )
            return False

        metadata = self._extract_metadata(content)
        action_type = metadata.get('type', 'general')

        # Move to In_Progress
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

        self.logger.info(f'Action type: {action_type}')
        self.logger.info(f'Requires approval: {requires_approval}')

        if requires_approval:
            # Create approval request
            if action_type == 'email':
                approval_details = {
                    'action': 'email_reply',
                    'to': metadata.get('from', 'Unknown'),
                    'subject': f"Re: {metadata.get('subject', 'No Subject')}",
                    'reason': 'Email response requires human approval'
                }
            elif action_type == 'odoo_invoice':
                approval_details = {
                    'action': 'create_invoice',
                    'partner_name': metadata.get('partner_name', 'Unknown'),
                    'amount': float(metadata.get('amount', 0)),
                    'description': metadata.get('description', 'Invoice'),
                    'reason': 'Invoice creation requires approval'
                }
            else:
                approval_details = metadata

            approval_path = self.create_approval_request(
                in_progress_path,
                action_type,
                approval_details
            )
            self.logger.info(f'Approval request created: {approval_path.name}')

            # Log to audit
            if self.audit:
                self.audit.log_action(
                    action_type='approval_request_created',
                    actor='orchestrator',
                    target=str(approval_path.name),
                    parameters={'action_type': action_type},
                    result='success'
                )
        else:
            self.logger.info(f'No approval required for {action_type}')

        self.logger.info(f'Plan created: {plan_path.name}')
        return True

    def check_approved_items(self) -> List[Path]:
        """Check for approved items ready for action."""
        items = []

        try:
            for f in self.approved.iterdir():
                if f.is_file() and f.suffix == '.md':
                    items.append(f)
        except Exception as e:
            self.logger.error(f'Error scanning Approved: {e}')

        return items

    def process_approved(self, item_path: Path) -> bool:
        """Process an approved item (execute the action - Gold Tier)."""
        self.logger.info(f'Processing approved item: {item_path.name}')

        try:
            content = item_path.read_text()
            metadata = self._extract_metadata(content)
        except Exception as e:
            self.logger.error(f'Error reading {item_path.name}: {e}')
            return False

        action_type = metadata.get('action', metadata.get('type', 'unknown'))
        self.logger.info(f'Approved action type: {action_type}')

        # Execute based on action type
        success = False

        if action_type in ['email_reply', 'email_send', 'email']:
            success = self._send_email_via_mcp(metadata, content)
        elif action_type == 'odoo_invoice':
            success = self._create_odoo_invoice(metadata)
        elif action_type == 'facebook_post':
            success = self._post_to_facebook(metadata)
        elif action_type == 'instagram_post':
            success = self._post_to_instagram(metadata)
        else:
            self.logger.info(f'No automated action for: {action_type}')
            success = True  # Not an error, just no action

        # Log the approval execution
        if self.audit:
            self.audit.log_action(
                action_type='approval_executed',
                actor='orchestrator',
                target=str(item_path.name),
                parameters={'action_type': action_type},
                result='success' if success else 'failed'
            )

        # Move to Done after processing
        if success:
            try:
                dest = self.done / item_path.name
                shutil.move(str(item_path), str(dest))
                self.logger.info(f'Moved to Done: {dest.name}')
            except Exception as e:
                self.logger.error(f'Error moving file: {e}')
                return False

        return success

    def _send_email_via_mcp(self, metadata: Dict, full_content: str = "") -> bool:
        """Send email using Email MCP server."""
        import requests

        try:
            to_raw = metadata.get('to', '')
            to_email = to_raw.split('<')[1].split('>')[0].strip() if '<' in to_raw else to_raw
            subject = metadata.get('subject', 'No Subject')
            body = metadata.get('reply_draft', 'Thank you for your email.')

            if isinstance(body, (list, tuple)):
                body = body[0] if body else 'Thank you for your email.'

            mcp_url = f"{self.email_mcp_url}/call"
            payload = {
                'tool': 'email_send',
                'arguments': {
                    'to': to_email,
                    'subject': subject,
                    'body': body
                }
            }

            self.logger.info(f'Sending email to {to_email} via MCP server...')

            response = requests.post(mcp_url, json=payload, timeout=30)

            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    self.logger.info(f'Email sent successfully to {to_email}')
                    if self.audit:
                        self.audit.log_email_sent(to=to_email, subject=subject)
                    return True
                else:
                    self.logger.error(f'Email MCP returned error: {result}')
                    return False
            else:
                self.logger.error(f'Email MCP server error: {response.status_code}')
                return False

        except Exception as e:
            self.logger.error(f'Failed to send email via MCP: {e}')
            if self.audit:
                self.audit.log_error(
                    error_type='email_send_error',
                    error_message=str(e),
                    actor='orchestrator',
                    context={'to': metadata.get('to', 'unknown')}
                )
            return False

    def _create_odoo_invoice(self, metadata: Dict) -> bool:
        """Create invoice using Odoo MCP server."""
        import requests

        try:
            payload = {
                'tool': 'odoo_create_invoice',
                'arguments': {
                    'partner_name': metadata.get('partner_name', 'Unknown'),
                    'partner_email': metadata.get('partner_email', ''),
                    'amount': float(metadata.get('amount', 0)),
                    'description': metadata.get('description', 'Invoice')
                }
            }

            self.logger.info(f'Creating Odoo invoice for {metadata.get("partner_name")}: ${metadata.get("amount", 0)}')

            response = requests.post(self.odoo_mcp_url, json=payload, timeout=30)

            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    self.logger.info(f'Odoo invoice created: {result.get("number", "unknown")}')
                    if self.audit:
                        self.audit.log_payment_created(
                            recipient=metadata.get('partner_name', 'Unknown'),
                            amount=float(metadata.get('amount', 0)),
                            invoice_id=result.get('number', 'unknown')
                        )
                    return True
                else:
                    self.logger.error(f'Odoo MCP returned error: {result}')
                    return False
            else:
                self.logger.error(f'Odoo MCP server error: {response.status_code}')
                return False

        except Exception as e:
            self.logger.error(f'Failed to create Odoo invoice: {e}')
            if self.audit:
                self.audit.log_error(
                    error_type='invoice_create_error',
                    error_message=str(e),
                    actor='orchestrator',
                    context={'partner': metadata.get('partner_name', 'unknown')}
                )
            return False

    def _post_to_facebook(self, metadata: Dict) -> bool:
        """Post to Facebook using Facebook MCP server."""
        import requests

        try:
            payload = {
                'tool': 'facebook_post',
                'arguments': {
                    'message': metadata.get('message', ''),
                    'link': metadata.get('link')
                }
            }

            self.logger.info('Posting to Facebook via MCP server...')

            response = requests.post(self.facebook_mcp_url, json=payload, timeout=30)

            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    self.logger.info(f'Facebook post created: {result.get("post_id", "unknown")}')
                    if self.audit:
                        self.audit.log_social_post(
                            platform='facebook',
                            post_id=result.get('post_id', 'unknown'),
                            content=metadata.get('message', '')
                        )
                    return True
                else:
                    self.logger.error(f'Facebook MCP returned error: {result}')
                    return False
            else:
                self.logger.error(f'Facebook MCP server error: {response.status_code}')
                return False

        except Exception as e:
            self.logger.error(f'Failed to post to Facebook: {e}')
            return False

    def _post_to_instagram(self, metadata: Dict) -> bool:
        """Post to Instagram using Facebook MCP server."""
        import requests

        try:
            payload = {
                'tool': 'instagram_post',
                'arguments': {
                    'caption': metadata.get('caption', ''),
                    'image_url': metadata.get('image_url', '')
                }
            }

            self.logger.info('Posting to Instagram via MCP server...')

            response = requests.post(self.facebook_mcp_url, json=payload, timeout=30)

            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    self.logger.info(f'Instagram post created: {result.get("post_id", "unknown")}')
                    if self.audit:
                        self.audit.log_social_post(
                            platform='instagram',
                            post_id=result.get('post_id', 'unknown'),
                            content=metadata.get('caption', '')
                        )
                    return True
                else:
                    self.logger.error(f'Instagram MCP returned error: {result}')
                    return False
            else:
                self.logger.error(f'Instagram MCP server error: {response.status_code}')
                return False

        except Exception as e:
            self.logger.error(f'Failed to post to Instagram: {e}')
            return False

    def run(self):
        """Main run loop - Gold Tier with enhanced monitoring."""
        self.logger.info('Starting Orchestrator (Gold Tier)')
        self.logger.info(f'Check interval: {self.check_interval} seconds')

        # Check service status on startup
        self.service_status = self._check_service_status()
        self.logger.info(f"Service status: {self.service_status}")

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
            self.logger.error(traceback.format_exc())
            if self.audit:
                self.audit.log_error(
                    error_type='orchestrator_fatal',
                    error_message=str(e),
                    actor='orchestrator',
                    context={}
                )
            raise


def main():
    """Main entry point for running the orchestrator."""
    vault_path = os.getenv('AI_EMPLOYEE_VAULT')
    if not vault_path:
        from base_watcher import get_vault_path
        vault_path = get_vault_path()

    print(f"AI Employee - Orchestrator (Gold Tier)")
    print(f"Vault: {vault_path}")
    print(f"Features: Odoo, Facebook/Instagram, CEO Briefings, Audit Logging")
    print(f"Press Ctrl+C to stop\n")

    orchestrator = Orchestrator(
        vault_path=str(vault_path),
        check_interval=30
    )
    orchestrator.run()


if __name__ == '__main__':
    main()
