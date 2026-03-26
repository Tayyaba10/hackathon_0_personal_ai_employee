"""
Audit Logger - Comprehensive activity logging for AI Employee.

Gold Tier Feature: Full audit trail for compliance and debugging

This logger:
1. Logs all actions with timestamps
2. Tracks actor (which agent/component)
3. Records approval status
4. Stores parameters and results
5. Supports search and analysis
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging


class AuditLogger:
    """Comprehensive audit logger for AI Employee."""

    def __init__(self, vault_path: str):
        """
        Initialize audit logger.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.logs_folder = self.vault_path / 'Logs'
        self.audit_folder = self.vault_path / 'Logs' / 'Audit'

        # Ensure folders exist
        self.logs_folder.mkdir(parents=True, exist_ok=True)
        self.audit_folder.mkdir(parents=True, exist_ok=True)

        # Setup audit logging
        self._setup_audit_logger()

        # In-memory cache for today's logs
        self.today = datetime.now().strftime('%Y-%m-%d')
        self.logs_cache: List[Dict[str, Any]] = []

    def _setup_audit_logger(self):
        """Configure audit logger."""
        self.audit_logger = logging.getLogger('Audit')
        self.audit_logger.setLevel(logging.INFO)

        # Remove existing handlers
        self.audit_logger.handlers = []

        # File handler for audit logs
        audit_file = self.audit_folder / f'audit_{self.today}.jsonl'
        file_handler = logging.FileHandler(audit_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)

        # Minimal formatter (just the message)
        formatter = logging.Formatter('%(message)s')
        file_handler.setFormatter(formatter)

        self.audit_logger.addHandler(file_handler)

    def log_action(
        self,
        action_type: str,
        actor: str,
        target: str,
        parameters: Dict[str, Any],
        result: str,
        approval_status: str = 'auto',
        approved_by: Optional[str] = None,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Log an action to the audit trail.

        Args:
            action_type: Type of action (e.g., 'email_send', 'payment_create')
            actor: Who/what performed the action (e.g., 'qwen_code', 'gmail_watcher')
            target: Target of the action (e.g., email address, payment recipient)
            parameters: Action parameters
            result: Result status ('success', 'failed', 'pending')
            approval_status: Approval status ('auto', 'approved', 'rejected', 'pending')
            approved_by: Who approved the action (if applicable)
            error: Error message (if failed)
            metadata: Additional metadata
        """
        timestamp = datetime.now().isoformat()

        log_entry = {
            'timestamp': timestamp,
            'action_type': action_type,
            'actor': actor,
            'target': target,
            'parameters': parameters,
            'result': result,
            'approval_status': approval_status,
            'approved_by': approved_by,
            'error': error,
            'metadata': metadata or {}
        }

        # Log to file (JSONL format for easy parsing)
        self.audit_logger.info(json.dumps(log_entry))

        # Add to cache
        self.logs_cache.append(log_entry)

        # Also log to standard logger for visibility
        logging.info(f"Audit: {action_type} by {actor} - {result}")

    def log_email_sent(
        self,
        to: str,
        subject: str,
        actor: str = 'qwen_code',
        approved_by: Optional[str] = None
    ):
        """Log email sent action."""
        self.log_action(
            action_type='email_send',
            actor=actor,
            target=to,
            parameters={'to': to, 'subject': subject},
            result='success',
            approval_status='approved' if approved_by else 'auto',
            approved_by=approved_by
        )

    def log_payment_created(
        self,
        recipient: str,
        amount: float,
        invoice_id: str,
        actor: str = 'qwen_code',
        approved_by: Optional[str] = None
    ):
        """Log payment creation action."""
        self.log_action(
            action_type='payment_create',
            actor=actor,
            target=recipient,
            parameters={
                'recipient': recipient,
                'amount': amount,
                'invoice_id': invoice_id
            },
            result='success',
            approval_status='approved' if approved_by else 'pending',
            approved_by=approved_by
        )

    def log_social_post(
        self,
        platform: str,
        post_id: str,
        content: str,
        actor: str = 'qwen_code',
        approved_by: Optional[str] = None
    ):
        """Log social media post action."""
        self.log_action(
            action_type=f'{platform}_post',
            actor=actor,
            target=platform,
            parameters={
                'platform': platform,
                'post_id': post_id,
                'content': content[:200]  # Truncate long content
            },
            result='success',
            approval_status='approved' if approved_by else 'auto',
            approved_by=approved_by
        )

    def log_file_processed(
        self,
        filename: str,
        action_type: str,
        result: str,
        actor: str = 'qwen_code'
    ):
        """Log file processing action."""
        self.log_action(
            action_type='file_processed',
            actor=actor,
            target=filename,
            parameters={'filename': filename, 'processing_type': action_type},
            result=result
        )

    def log_error(
        self,
        error_type: str,
        error_message: str,
        actor: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """Log error occurrence."""
        self.log_action(
            action_type='error',
            actor=actor,
            target=error_type,
            parameters=context or {},
            result='failed',
            error=error_message
        )

    def get_todays_logs(self) -> List[Dict[str, Any]]:
        """Get today's audit logs from cache."""
        return self.logs_cache

    def get_logs_by_date(
        self,
        date: str,
        action_type: Optional[str] = None,
        actor: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get logs for a specific date.

        Args:
            date: Date string (YYYY-MM-DD)
            action_type: Filter by action type (optional)
            actor: Filter by actor (optional)

        Returns:
            List of matching log entries
        """
        audit_file = self.audit_folder / f'audit_{date}.jsonl'

        if not audit_file.exists():
            return []

        logs = []
        with open(audit_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    log = json.loads(line.strip())

                    # Apply filters
                    if action_type and log.get('action_type') != action_type:
                        continue
                    if actor and log.get('actor') != actor:
                        continue

                    logs.append(log)
                except json.JSONDecodeError:
                    continue

        return logs

    def get_errors(self, date: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get error logs.

        Args:
            date: Date string (optional, defaults to today)

        Returns:
            List of error logs
        """
        if date is None:
            date = self.today

        logs = self.get_logs_by_date(date)
        return [log for log in logs if log.get('result') == 'failed' or log.get('error')]

    def generate_daily_report(self, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate daily audit report.

        Args:
            date: Date string (optional, defaults to today)

        Returns:
            Report dictionary
        """
        if date is None:
            date = self.today

        logs = self.get_logs_by_date(date)

        # Calculate statistics
        total_actions = len(logs)
        successful = sum(1 for log in logs if log.get('result') == 'success')
        failed = sum(1 for log in logs if log.get('result') == 'failed')

        # Group by action type
        by_type = {}
        for log in logs:
            action_type = log.get('action_type', 'unknown')
            if action_type not in by_type:
                by_type[action_type] = 0
            by_type[action_type] += 1

        # Group by actor
        by_actor = {}
        for log in logs:
            actor = log.get('actor', 'unknown')
            if actor not in by_actor:
                by_actor[actor] = 0
            by_actor[actor] += 1

        return {
            'date': date,
            'total_actions': total_actions,
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / total_actions * 100) if total_actions > 0 else 0,
            'by_type': by_type,
            'by_actor': by_actor,
            'errors': self.get_errors(date)
        }


# Global audit logger instance
_audit_logger: Optional[AuditLogger] = None


def get_audit_logger(vault_path: Optional[str] = None) -> AuditLogger:
    """Get or create global audit logger instance."""
    global _audit_logger

    if _audit_logger is None and vault_path:
        _audit_logger = AuditLogger(vault_path)

    if _audit_logger is None:
        raise ValueError("AuditLogger not initialized. Call get_audit_logger(vault_path) first.")

    return _audit_logger


def init_audit_logger(vault_path: str) -> AuditLogger:
    """Initialize global audit logger."""
    global _audit_logger
    _audit_logger = AuditLogger(vault_path)
    return _audit_logger
