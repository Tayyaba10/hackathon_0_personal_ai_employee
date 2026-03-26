"""
Scheduler Module - Cron/Task Scheduler integration for AI Employee.

This module provides scheduling capabilities for:
- Daily briefings
- Weekly audits
- Scheduled social media posts
- Periodic watcher health checks

Silver Tier Deliverable: Basic scheduling via cron or Task Scheduler
"""

import os
import json
import subprocess
import platform
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
import logging


class TaskScheduler:
    """
    Cross-platform task scheduler for AI Employee.
    
    On Windows: Uses Task Scheduler via schtasks
    On macOS/Linux: Uses cron
    
    Usage:
        scheduler = TaskScheduler(vault_path='/path/to/vault')
        scheduler.schedule_daily('daily_briefing', '08:00', 'python daily_briefing.py')
        scheduler.list_scheduled()
    """
    
    def __init__(self, vault_path: str, log_path: Optional[str] = None):
        """
        Initialize the scheduler.
        
        Args:
            vault_path: Path to the Obsidian vault
            log_path: Path for scheduler logs (default: vault/Logs/scheduler.log)
        """
        self.vault_path = Path(vault_path)
        self.logs_path = Path(log_path) if log_path else self.vault_path / 'Logs'
        self.logs_path.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Platform detection
        self.system = platform.system()
        self.task_name_prefix = "AIEmployee_"
        
        self.logger.info(f'TaskScheduler initialized for {self.system}')
        self.logger.info(f'Vault: {self.vault_path}')
    
    def _setup_logging(self):
        """Configure logging."""
        log_file = self.logs_path / f'scheduler_{datetime.now().strftime("%Y-%m-%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('TaskScheduler')
    
    def _get_python_path(self) -> str:
        """Get the current Python executable path."""
        return subprocess.check_output(['where', 'python'] if self.system == 'Windows' else ['which', 'python3']).decode().strip().split('\n')[0]
    
    def _get_script_dir(self) -> str:
        """Get the watchers directory path."""
        return str(Path(__file__).parent)
    
    def schedule_daily(self, task_name: str, time_str: str, command: str,
                       args: Optional[List[str]] = None) -> Dict:
        """
        Schedule a task to run daily.
        
        Args:
            task_name: Name for the scheduled task
            time_str: Time in HH:MM format (24-hour)
            command: Command to execute (e.g., 'python script.py')
            args: Optional list of arguments
            
        Returns:
            Dict with scheduling result
        """
        full_task_name = f"{self.task_name_prefix}{task_name}"
        
        if self.system == 'Windows':
            return self._schedule_windows(task_name, time_str, command, args, daily=True)
        else:
            return self._schedule_cron(task_name, time_str, command, args, daily=True)
    
    def schedule_weekly(self, task_name: str, day_of_week: str, time_str: str,
                        command: str, args: Optional[List[str]] = None) -> Dict:
        """
        Schedule a task to run weekly.
        
        Args:
            task_name: Name for the scheduled task
            day_of_week: Day name (MON, TUE, WED, THU, FRI, SAT, SUN)
            time_str: Time in HH:MM format (24-hour)
            command: Command to execute
            args: Optional list of arguments
            
        Returns:
            Dict with scheduling result
        """
        full_task_name = f"{self.task_name_prefix}{task_name}"
        
        if self.system == 'Windows':
            return self._schedule_windows_weekly(task_name, day_of_week, time_str, command, args)
        else:
            return self._schedule_cron_weekly(task_name, day_of_week, time_str, command, args)
    
    def _schedule_windows(self, task_name: str, time_str: str, command: str,
                          args: Optional[List[str]] = None, daily: bool = True) -> Dict:
        """Schedule task on Windows using schtasks."""
        full_task_name = f"{self.task_name_prefix}{task_name}"
        
        # Build command
        python_path = self._get_python_path()
        script_dir = self._get_script_dir()
        
        if args:
            full_command = f'"{python_path}" "{script_dir}\\{command}" {" ".join(args)}'
        else:
            full_command = f'"{python_path}" "{script_dir}\\{command}"'
        
        # Build schtasks command
        schtasks_cmd = [
            'schtasks', '/Create',
            '/TN', full_task_name,
            '/TR', full_command,
            '/SC', 'DAILY' if daily else 'WEEKLY',
            '/ST', time_str,
            '/RL', 'HIGHEST',
            '/F'  # Force overwrite if exists
        ]
        
        self.logger.info(f'Creating Windows scheduled task: {full_task_name}')
        self.logger.info(f'Command: {" ".join(schtasks_cmd)}')
        
        try:
            result = subprocess.run(schtasks_cmd, capture_output=True, text=True, check=True)
            self.logger.info(f'Task scheduled successfully: {result.stdout}')
            return {
                'success': True,
                'task_name': full_task_name,
                'schedule': f'Daily at {time_str}' if daily else 'Weekly',
                'message': result.stdout.strip()
            }
        except subprocess.CalledProcessError as e:
            self.logger.error(f'Failed to schedule task: {e.stderr}')
            return {
                'success': False,
                'error': e.stderr,
                'task_name': full_task_name
            }
    
    def _schedule_windows_weekly(self, task_name: str, day_of_week: str,
                                  time_str: str, command: str,
                                  args: Optional[List[str]] = None) -> Dict:
        """Schedule weekly task on Windows."""
        full_task_name = f"{self.task_name_prefix}{task_name}"
        
        # Map day names to schtasks format
        day_map = {
            'MON': 'MONDAY', 'TUE': 'TUESDAY', 'WED': 'WEDNESDAY',
            'THU': 'THURSDAY', 'FRI': 'FRIDAY', 'SAT': 'SATURDAY', 'SUN': 'SUNDAY'
        }
        day = day_map.get(day_of_week.upper(), 'MONDAY')
        
        python_path = self._get_python_path()
        script_dir = self._get_script_dir()
        
        if args:
            full_command = f'"{python_path}" "{script_dir}\\{command}" {" ".join(args)}'
        else:
            full_command = f'"{python_path}" "{script_dir}\\{command}"'
        
        schtasks_cmd = [
            'schtasks', '/Create',
            '/TN', full_task_name,
            '/TR', full_command,
            '/SC', 'WEEKLY',
            '/D', day,
            '/ST', time_str,
            '/RL', 'HIGHEST',
            '/F'
        ]
        
        self.logger.info(f'Creating Windows weekly task: {full_task_name} on {day}')
        
        try:
            result = subprocess.run(schtasks_cmd, capture_output=True, text=True, check=True)
            return {
                'success': True,
                'task_name': full_task_name,
                'schedule': f'Weekly on {day} at {time_str}',
                'message': result.stdout.strip()
            }
        except subprocess.CalledProcessError as e:
            return {
                'success': False,
                'error': e.stderr,
                'task_name': full_task_name
            }
    
    def _schedule_cron(self, task_name: str, time_str: str, command: str,
                       args: Optional[List[str]] = None, daily: bool = True) -> Dict:
        """Schedule task using cron (macOS/Linux)."""
        python_path = self._get_python_path()
        script_dir = self._get_script_dir()
        
        if args:
            full_command = f'{python_path} {script_dir}/{command} {" ".join(args)}'
        else:
            full_command = f'{python_path} {script_dir}/{command}'
        
        # Parse time
        hour, minute = time_str.split(':')
        
        # Build cron entry (daily at specified time)
        cron_entry = f'{minute} {hour} * * * {full_command} # {self.task_name_prefix}{task_name}'
        
        self.logger.info(f'Adding cron entry: {cron_entry}')
        
        try:
            # Get current crontab
            result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
            current_crontab = result.stdout if result.returncode == 0 else ''
            
            # Remove existing entry for this task
            lines = current_crontab.split('\n')
            new_lines = [l for l in lines if f'{self.task_name_prefix}{task_name}' not in l]
            
            # Add new entry
            new_lines.append(cron_entry)
            new_crontab = '\n'.join(new_lines)
            
            # Install new crontab
            proc = subprocess.Popen(['crontab', '-'], stdin=subprocess.PIPE, text=True)
            proc.communicate(input=new_crontab)
            
            self.logger.info('Cron job scheduled successfully')
            return {
                'success': True,
                'task_name': f'{self.task_name_prefix}{task_name}',
                'schedule': f'Daily at {time_str}'
            }
        except Exception as e:
            self.logger.error(f'Failed to schedule cron job: {e}')
            return {
                'success': False,
                'error': str(e),
                'task_name': f'{self.task_name_prefix}{task_name}'
            }
    
    def _schedule_cron_weekly(self, task_name: str, day_of_week: str,
                              time_str: str, command: str,
                              args: Optional[List[str]] = None) -> Dict:
        """Schedule weekly task using cron."""
        python_path = self._get_python_path()
        script_dir = self._get_script_dir()
        
        if args:
            full_command = f'{python_path} {script_dir}/{command} {" ".join(args)}'
        else:
            full_command = f'{python_path} {script_dir}/{command}'
        
        # Map day names to cron format (0=Sunday, 1=Monday, etc.)
        day_map = {'SUN': 0, 'MON': 1, 'TUE': 2, 'WED': 3, 'THU': 4, 'FRI': 5, 'SAT': 6}
        day_num = day_map.get(day_of_week.upper(), 1)
        
        hour, minute = time_str.split(':')
        
        # Cron entry: minute hour day-of-month month day-of-week
        cron_entry = f'{minute} {hour} * * {day_num} {full_command} # {self.task_name_prefix}{task_name}'
        
        self.logger.info(f'Adding weekly cron entry for {day_of_week}: {cron_entry}')
        
        try:
            result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
            current_crontab = result.stdout if result.returncode == 0 else ''
            
            lines = current_crontab.split('\n')
            new_lines = [l for l in lines if f'{self.task_name_prefix}{task_name}' not in l]
            new_lines.append(cron_entry)
            new_crontab = '\n'.join(new_lines)
            
            proc = subprocess.Popen(['crontab', '-'], stdin=subprocess.PIPE, text=True)
            proc.communicate(input=new_crontab)
            
            return {
                'success': True,
                'task_name': f'{self.task_name_prefix}{task_name}',
                'schedule': f'Weekly on {day_of_week} at {time_str}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'task_name': f'{self.task_name_prefix}{task_name}'
            }
    
    def list_scheduled(self) -> List[Dict]:
        """List all scheduled AI Employee tasks."""
        tasks = []
        
        if self.system == 'Windows':
            try:
                result = subprocess.run(
                    ['schtasks', '/Query', '/FO', 'JSON', '/TN', self.task_name_prefix],
                    capture_output=True, text=True
                )
                if result.returncode == 0:
                    data = json.loads(result.stdout)
                    for task_list in data.values():
                        for task in task_list:
                            tasks.append({
                                'name': task.get('TaskName', ''),
                                'status': task.get('Status', ''),
                                'next_run': task.get('Next Run Time', '')
                            })
            except Exception as e:
                self.logger.error(f'Error listing tasks: {e}')
        else:
            try:
                result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
                if result.returncode == 0:
                    for line in result.stdout.split('\n'):
                        if self.task_name_prefix in line:
                            parts = line.split('#')
                            tasks.append({
                                'name': parts[1].strip() if len(parts) > 1 else 'Unknown',
                                'cron': parts[0].strip()
                            })
            except Exception as e:
                self.logger.error(f'Error listing cron jobs: {e}')
        
        return tasks
    
    def remove_task(self, task_name: str) -> Dict:
        """Remove a scheduled task."""
        full_task_name = f"{self.task_name_prefix}{task_name}"
        
        if self.system == 'Windows':
            try:
                subprocess.run(
                    ['schtasks', '/Delete', '/TN', full_task_name, '/F'],
                    capture_output=True, text=True, check=True
                )
                return {'success': True, 'message': f'Task {full_task_name} removed'}
            except subprocess.CalledProcessError as e:
                return {'success': False, 'error': e.stderr}
        else:
            try:
                result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
                current_crontab = result.stdout if result.returncode == 0 else ''
                
                new_lines = [
                    l for l in current_crontab.split('\n')
                    if full_task_name not in l
                ]
                new_crontab = '\n'.join(new_lines)
                
                if new_crontab.strip():
                    proc = subprocess.Popen(['crontab', '-'], stdin=subprocess.PIPE, text=True)
                    proc.communicate(input=new_crontab)
                else:
                    subprocess.run(['crontab', '-r'])
                
                return {'success': True, 'message': f'Task {full_task_name} removed'}
            except Exception as e:
                return {'success': False, 'error': str(e)}


def create_default_schedules(vault_path: str):
    """
    Create default scheduled tasks for AI Employee.
    
    - Daily Briefing at 8:00 AM
    - Weekly Audit on Monday at 9:00 AM
    - Hourly health check
    """
    scheduler = TaskScheduler(vault_path)
    
    results = []
    
    # Daily Briefing at 8:00 AM
    results.append(scheduler.schedule_daily(
        'daily_briefing',
        '08:00',
        'orchestrator.py',
        ['--action', 'daily_briefing']
    ))
    
    # Weekly Audit on Monday at 9:00 AM
    results.append(scheduler.schedule_weekly(
        'weekly_audit',
        'MON',
        '09:00',
        'orchestrator.py',
        ['--action', 'weekly_audit']
    ))
    
    # Log results
    for result in results:
        if result.get('success'):
            print(f"✓ Scheduled: {result.get('task_name')} - {result.get('schedule')}")
        else:
            print(f"✗ Failed: {result.get('task_name')} - {result.get('error')}")
    
    return results


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Employee Task Scheduler')
    parser.add_argument('action', choices=['schedule', 'list', 'remove', 'setup-defaults'],
                       help='Action to perform')
    parser.add_argument('--vault', type=str, help='Path to Obsidian vault')
    parser.add_argument('--name', type=str, help='Task name')
    parser.add_argument('--time', type=str, help='Time (HH:MM)')
    parser.add_argument('--day', type=str, help='Day of week (for weekly tasks)')
    parser.add_argument('--command', type=str, help='Command to run')
    
    args = parser.parse_args()
    
    vault_path = args.vault or os.getenv('AI_EMPLOYEE_VAULT')
    if not vault_path:
        from base_watcher import get_vault_path
        vault_path = str(get_vault_path())
    
    scheduler = TaskScheduler(vault_path)
    
    if args.action == 'list':
        tasks = scheduler.list_scheduled()
        print(f"\nScheduled Tasks ({len(tasks)}):")
        for task in tasks:
            print(f"  - {task.get('name')}")
            for key, value in task.items():
                if key != 'name':
                    print(f"    {key}: {value}")
    
    elif args.action == 'setup-defaults':
        print("Setting up default schedules...")
        create_default_schedules(vault_path)
    
    elif args.action == 'remove' and args.name:
        result = scheduler.remove_task(args.name)
        if result.get('success'):
            print(f"✓ {result.get('message')}")
        else:
            print(f"✗ {result.get('error')}")
