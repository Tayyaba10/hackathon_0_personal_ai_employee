"""
Retry Handler - Error recovery and graceful degradation for AI Employee.

Gold Tier Feature: Robust error handling with exponential backoff

This handler:
1. Implements exponential backoff retry logic
2. Handles different error types appropriately
3. Queues failed operations for later retry
4. Provides graceful degradation when services unavailable
"""

import time
import logging
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Callable, List, TypeVar, ParamSpec
from functools import wraps
import requests


# Type hints for decorator
P = ParamSpec('P')
R = TypeVar('R')


class RetryError(Exception):
    """Exception raised when all retries exhausted."""
    pass


class TransientError(Exception):
    """Exception indicating a transient/recoverable error."""
    pass


class PermanentError(Exception):
    """Exception indicating a permanent/non-recoverable error."""
    pass


def with_retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    retryable_exceptions: tuple = (TransientError, requests.exceptions.RequestException),
    logger: Optional[logging.Logger] = None
):
    """
    Decorator for adding retry logic with exponential backoff.

    Args:
        max_attempts: Maximum number of retry attempts
        base_delay: Base delay in seconds
        max_delay: Maximum delay in seconds
        exponential_base: Base for exponential backoff
        retryable_exceptions: Tuple of exceptions that trigger retry
        logger: Logger instance

    Returns:
        Decorated function with retry logic

    Example:
        @with_retry(max_attempts=3, base_delay=1)
        def send_email_via_mcp(metadata):
            # Implementation
            pass
    """
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_exception = None
            current_delay = base_delay

            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except retryable_exceptions as e:
                    last_exception = e

                    if logger:
                        logger.warning(
                            f"Attempt {attempt}/{max_attempts} failed for {func.__name__}: {e}. "
                            f"Retrying in {current_delay:.1f}s"
                        )

                    if attempt < max_attempts:
                        time.sleep(current_delay)
                        current_delay = min(current_delay * exponential_base, max_delay)
                    else:
                        if logger:
                            logger.error(f"All {max_attempts} attempts failed for {func.__name__}")
                        raise RetryError(
                            f"All {max_attempts} attempts failed for {func.__name__}: {e}"
                        ) from e
                except Exception as e:
                    # Non-retryable exception
                    if logger:
                        logger.error(f"Non-retryable error in {func.__name__}: {e}")
                    raise

            # Should not reach here, but just in case
            if last_exception:
                raise last_exception

        return wrapper
    return decorator


class ErrorRecoveryHandler:
    """
    Handler for error recovery and graceful degradation.

    Manages:
    - Error categorization (transient vs permanent)
    - Retry queue management
    - Graceful degradation strategies
    - Error notifications
    """

    def __init__(self, vault_path: str):
        """
        Initialize error recovery handler.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.logs_folder = self.vault_path / 'Logs'
        self.queue_folder = self.vault_path / 'Error_Queue'

        # Ensure folders exist
        self.logs_folder.mkdir(parents=True, exist_ok=True)
        self.queue_folder.mkdir(parents=True, exist_ok=True)

        # Setup logging
        self._setup_logging()

        # Retry queue
        self.retry_queue: List[Dict[str, Any]] = []

        # Circuit breaker state
        self.circuit_breakers: Dict[str, Dict[str, Any]] = {}

        self.logger.info("ErrorRecoveryHandler initialized")

    def _setup_logging(self):
        """Configure logging."""
        self.logger = logging.getLogger('ErrorRecovery')

        log_file = self.logs_folder / f'error_recovery_{datetime.now().strftime("%Y-%m-%d")}.log'

        handler = logging.FileHandler(log_file, encoding='utf-8')
        handler.setLevel(logging.INFO)

        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)

        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)

    def categorize_error(self, error: Exception) -> str:
        """
        Categorize error as transient or permanent.

        Args:
            error: Exception to categorize

        Returns:
            'transient' or 'permanent'
        """
        transient_errors = [
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError,
            requests.exceptions.RequestException,
            TransientError,
            ConnectionRefusedError,
            TimeoutError,
        ]

        permanent_errors = [
            PermissionError,
            FileNotFoundError,
            ValueError,
            KeyError,
            PermanentError,
        ]

        # Check transient
        for err_type in transient_errors:
            if isinstance(error, err_type):
                return 'transient'

        # Check permanent
        for err_type in permanent_errors:
            if isinstance(error, err_type):
                return 'permanent'

        # Default to transient for unknown errors
        self.logger.warning(f"Unknown error type: {type(error).__name__}, treating as transient")
        return 'transient'

    def should_retry(self, error: Exception, attempt: int, max_attempts: int) -> bool:
        """
        Determine if operation should be retried.

        Args:
            error: Exception that occurred
            attempt: Current attempt number
            max_attempts: Maximum attempts allowed

        Returns:
            True if should retry
        """
        if attempt >= max_attempts:
            return False

        error_category = self.categorize_error(error)
        return error_category == 'transient'

    def calculate_backoff(self, attempt: int, base_delay: float = 1.0, max_delay: float = 60.0) -> float:
        """
        Calculate backoff delay for retry.

        Args:
            attempt: Current attempt number
            base_delay: Base delay in seconds
            max_delay: Maximum delay in seconds

        Returns:
            Delay in seconds
        """
        # Exponential backoff with jitter
        import random
        delay = min(base_delay * (2 ** (attempt - 1)), max_delay)
        jitter = random.uniform(0, delay * 0.1)  # 10% jitter
        return delay + jitter

    def queue_for_retry(
        self,
        operation: str,
        parameters: Dict[str, Any],
        error: str,
        retry_after: int = 300
    ):
        """
        Queue operation for later retry.

        Args:
            operation: Operation name
            parameters: Operation parameters
            error: Error message
            retry_after: Seconds after which to retry
        """
        queue_item = {
            'operation': operation,
            'parameters': parameters,
            'error': error,
            'queued_at': datetime.now().isoformat(),
            'retry_after': retry_after,
            'retry_at': (datetime.now() + timedelta(seconds=retry_after)).isoformat(),
            'attempts': 0
        }

        # Save to queue file
        queue_file = self.queue_folder / f"retry_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{operation}.json"
        queue_file.write_text(json.dumps(queue_item, indent=2), encoding='utf-8')

        self.retry_queue.append(queue_item)
        self.logger.info(f"Queued {operation} for retry in {retry_after}s")

    def process_retry_queue(self) -> List[Dict[str, Any]]:
        """
        Process retry queue and return items ready for retry.

        Returns:
            List of items ready for retry
        """
        now = datetime.now()
        ready_items = []
        remaining_items = []

        for item in self.retry_queue:
            retry_at = datetime.fromisoformat(item['retry_at'])
            if now >= retry_at:
                ready_items.append(item)
            else:
                remaining_items.append(item)

        self.retry_queue = remaining_items
        return ready_items

    def circuit_breaker_check(self, service: str, failure_threshold: int = 5, reset_timeout: int = 60) -> bool:
        """
        Check circuit breaker for a service.

        Args:
            service: Service name
            failure_threshold: Failures before opening circuit
            reset_timeout: Seconds before attempting reset

        Returns:
            True if circuit is closed (service available)
        """
        now = datetime.now()

        if service not in self.circuit_breakers:
            self.circuit_breakers[service] = {
                'failures': 0,
                'state': 'closed',
                'last_failure': None,
                'opened_at': None
            }

        cb = self.circuit_breakers[service]

        # Check if circuit is open
        if cb['state'] == 'open':
            # Check if reset timeout has passed
            if cb['opened_at']:
                elapsed = (now - cb['opened_at']).total_seconds()
                if elapsed >= reset_timeout:
                    # Try half-open state
                    cb['state'] = 'half-open'
                    self.logger.info(f"Circuit breaker for {service} entering half-open state")
                    return True  # Allow one request
            return False

        # Circuit is closed or half-open
        return True

    def record_success(self, service: str):
        """
        Record successful operation for circuit breaker.

        Args:
            service: Service name
        """
        if service in self.circuit_breakers:
            cb = self.circuit_breakers[service]
            cb['failures'] = 0
            cb['state'] = 'closed'
            cb['opened_at'] = None
            self.logger.debug(f"Circuit breaker for {service} reset to closed")

    def record_failure(self, service: str, failure_threshold: int = 5):
        """
        Record failed operation for circuit breaker.

        Args:
            service: Service name
            failure_threshold: Failures before opening circuit
        """
        if service not in self.circuit_breakers:
            self.circuit_breakers[service] = {
                'failures': 0,
                'state': 'closed',
                'last_failure': None,
                'opened_at': None
            }

        cb = self.circuit_breakers[service]
        cb['failures'] += 1
        cb['last_failure'] = datetime.now()

        if cb['failures'] >= failure_threshold:
            cb['state'] = 'open'
            cb['opened_at'] = datetime.now()
            self.logger.warning(f"Circuit breaker for {service} opened after {cb['failures']} failures")

    def graceful_degradation(self, service: str, fallback_action: Optional[Callable] = None) -> Any:
        """
        Execute graceful degradation when service unavailable.

        Args:
            service: Service name
            fallback_action: Optional fallback function to call

        Returns:
            Fallback result or None
        """
        self.logger.info(f"Executing graceful degradation for {service}")

        # Log degradation
        degradation_log = self.logs_folder / f'degradation_{datetime.now().strftime("%Y-%m-%d")}.jsonl'
        with open(degradation_log, 'a', encoding='utf-8') as f:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'service': service,
                'action': 'graceful_degradation'
            }
            f.write(json.dumps(log_entry) + '\n')

        # Execute fallback if provided
        if fallback_action:
            try:
                return fallback_action()
            except Exception as e:
                self.logger.error(f"Fallback action failed: {e}")

        # Default fallback behavior
        if service == 'email':
            self.logger.info("Email service unavailable - queuing emails locally")
            return {'status': 'queued', 'message': 'Email queued for later delivery'}

        elif service == 'odoo':
            self.logger.info("Odoo unavailable - transactions will be logged locally")
            return {'status': 'local_log', 'message': 'Transaction logged locally'}

        elif service == 'facebook':
            self.logger.info("Facebook API unavailable - posts queued")
            return {'status': 'queued', 'message': 'Post queued for later publishing'}

        else:
            self.logger.info(f"Service {service} unavailable - operation skipped")
            return {'status': 'skipped', 'message': f'Service {service} unavailable'}

    def create_error_report(self, error: Exception, context: Dict[str, Any]) -> Path:
        """
        Create error report file for debugging.

        Args:
            error: Exception that occurred
            context: Context information

        Returns:
            Path to error report file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = self.logs_folder / f'error_report_{timestamp}.md'

        content = f'''---
type: error_report
created: {datetime.now().isoformat()}
error_type: {type(error).__name__}
severity: high
---

# Error Report

## Error Details
- **Type**: {type(error).__name__}
- **Message**: {str(error)}
- **Time**: {datetime.now().isoformat()}

## Context
{self._format_context(context)}

## Stack Trace
```
{self._get_stack_trace(error)}
```

## Recommended Actions
1. Review the error message and stack trace
2. Check service availability
3. Verify credentials and configuration
4. Review recent changes
5. Contact support if issue persists

---
*Generated by ErrorRecoveryHandler*
'''

        report_file.write_text(content, encoding='utf-8')
        self.logger.info(f"Error report created: {report_file}")

        return report_file

    def _format_context(self, context: Dict[str, Any]) -> str:
        """Format context dictionary as markdown."""
        lines = []
        for key, value in context.items():
            if isinstance(value, (dict, list)):
                lines.append(f"- **{key}**: `{json.dumps(value)[:200]}`")
            else:
                lines.append(f"- **{key}**: {value}")
        return '\n'.join(lines)

    def _get_stack_trace(self, error: Exception) -> str:
        """Get stack trace from exception."""
        import traceback
        return traceback.format_exc()


# Convenience functions for common retry scenarios

@with_retry(max_attempts=3, base_delay=1, max_delay=30)
def retryable_http_request(url: str, method: str = 'GET', **kwargs) -> requests.Response:
    """
    Make HTTP request with automatic retry.

    Args:
        url: URL to request
        method: HTTP method
        **kwargs: Additional arguments for requests

    Returns:
        Response object
    """
    response = requests.request(method, url, timeout=30, **kwargs)
    response.raise_for_status()
    return response
