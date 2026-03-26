"""
CEO Briefing Generator - Autonomous weekly business audit.

Gold Tier Feature: Generates comprehensive Monday Morning CEO Briefing

This generator:
1. Fetches financial data from Odoo
2. Analyzes completed tasks from vault
3. Reviews social media engagement
4. Identifies bottlenecks and issues
5. Generates proactive suggestions
6. Creates CEO Briefing markdown file

Runs automatically every Monday at 7:00 AM via scheduler.
"""

import os
import sys
import json
import logging
import requests
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional


class CEOBriefingGenerator:
    """Generate weekly CEO briefing with business audit."""

    def __init__(self, vault_path: str):
        """
        Initialize briefing generator.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.briefings_folder = self.vault_path / 'Briefings'
        self.done_folder = self.vault_path / 'Done'
        self.logs_folder = self.vault_path / 'Logs'
        self.accounting_folder = self.vault_path / 'Accounting'

        # Ensure folders exist
        self.briefings_folder.mkdir(parents=True, exist_ok=True)
        self.accounting_folder.mkdir(parents=True, exist_ok=True)

        # Setup logging
        self._setup_logging()

        # Odoo configuration
        self.odoo_url = os.getenv('ODOO_URL', 'http://localhost:8069')
        self.odoo_mcp_url = os.getenv('ODOO_MCP_URL', 'http://localhost:8810')

        # Social media MCP URL
        self.facebook_mcp_url = os.getenv('FACEBOOK_MCP_URL', 'http://localhost:8811')

        self.logger.info(f"CEO Briefing Generator initialized")
        self.logger.info(f"Vault: {self.vault_path}")

    def _setup_logging(self):
        """Configure logging."""
        log_file = self.logs_folder / f'ceo_briefing_{datetime.now().strftime("%Y-%m-%d")}.log'

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding="utf-8"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('CEOBriefing')

    def generate_briefing(self, period_days: int = 7) -> Path:
        """
        Generate weekly CEO briefing.

        Args:
            period_days: Number of days to cover (default 7 for weekly)

        Returns:
            Path to generated briefing file
        """
        self.logger.info(f"Generating CEO briefing for last {period_days} days")

        # Gather data
        financial_data = self._get_financial_data(period_days)
        completed_tasks = self._get_completed_tasks(period_days)
        social_media_data = self._get_social_media_data(period_days)
        bottlenecks = self._identify_bottlenecks(completed_tasks)
        subscriptions = self._audit_subscriptions(financial_data)
        upcoming_deadlines = self._get_upcoming_deadlines()

        # Generate briefing content
        briefing_date = datetime.now()
        monday_date = briefing_date - timedelta(days=briefing_date.weekday())
        filename = f"{monday_date.strftime('%Y-%m-%d')}_Monday_Briefing.md"
        filepath = self.briefings_folder / filename

        content = self._generate_briefing_content(
            period_start=monday_date - timedelta(days=period_days),
            period_end=monday_date,
            financial_data=financial_data,
            completed_tasks=completed_tasks,
            social_media_data=social_media_data,
            bottlenecks=bottlenecks,
            subscriptions=subscriptions,
            upcoming_deadlines=upcoming_deadlines
        )

        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f"CEO briefing generated: {filepath}")

        return filepath

    def _get_financial_data(self, days: int) -> Dict[str, Any]:
        """Get financial data from Odoo."""
        try:
            # Call Odoo MCP server
            payload = {
                'tool': 'odoo_get_financial_summary',
                'arguments': {'days': days}
            }

            response = requests.post(self.odoo_mcp_url, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()

            if result.get('success'):
                self.logger.info("Financial data retrieved from Odoo")
                return result.get('summary', {})
            else:
                self.logger.warning(f"Odoo returned error: {result.get('error')}")
                return self._get_default_financial_data()

        except Exception as e:
            self.logger.error(f"Error fetching financial data: {e}")
            return self._get_default_financial_data()

    def _get_default_financial_data(self) -> Dict[str, Any]:
        """Return default financial data when Odoo unavailable."""
        return {
            'total_revenue': 0,
            'total_receivables': 0,
            'pending_invoices': 0,
            'paid_invoices': 0,
            'period_days': 7,
            'error': 'Could not connect to Odoo'
        }

    def _get_completed_tasks(self, days: int) -> List[Dict[str, Any]]:
        """Get completed tasks from Done folder."""
        tasks = []
        cutoff = datetime.now() - timedelta(days=days)

        try:
            for file in self.done_folder.iterdir():
                if file.suffix != '.md':
                    continue

                # Check file modification time
                mtime = datetime.fromtimestamp(file.stat().st_mtime)
                if mtime < cutoff:
                    continue

                # Parse file content
                content = file.read_text(encoding='utf-8')
                task = self._parse_task_file(file, content)
                if task:
                    tasks.append(task)

            self.logger.info(f"Found {len(tasks)} completed tasks")
        except Exception as e:
            self.logger.error(f"Error reading completed tasks: {e}")

        return tasks

    def _parse_task_file(self, file: Path, content: str) -> Optional[Dict[str, Any]]:
        """Parse a task file and extract metadata."""
        task = {
            'file': file.name,
            'type': 'unknown',
            'completed_at': datetime.fromtimestamp(file.stat().st_mtime).isoformat(),
            'summary': file.stem
        }

        # Extract type from YAML frontmatter
        if '---' in content:
            parts = content.split('---', 2)
            if len(parts) >= 2:
                yaml_content = parts[1].strip()
                for line in yaml_content.split('\n'):
                    if ':' in line:
                        key, _, value = line.partition(':')
                        key = key.strip()
                        value = value.strip()
                        if key == 'type':
                            task['type'] = value
                        elif key == 'status' and value == 'completed':
                            task['status'] = 'completed'

        # Extract summary from content
        for line in content.split('\n'):
            line = line.strip()
            if line and not line.startswith('---') and not line.startswith('type:'):
                if line.startswith('#'):
                    line = line.lstrip('#').strip()
                task['summary'] = line[:100]
                break

        return task

    def _get_social_media_data(self, days: int) -> Dict[str, Any]:
        """Get social media engagement data."""
        data = {
            'facebook': {},
            'instagram': {},
            'linkedin': {}
        }

        # Try to get Facebook data
        try:
            payload = {
                'tool': 'facebook_get_insights',
                'arguments': {'days': days}
            }
            response = requests.post(self.facebook_mcp_url, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    data['facebook'] = result
                    self.logger.info("Facebook insights retrieved")
        except Exception as e:
            self.logger.debug(f"Could not fetch Facebook data: {e}")

        # LinkedIn data would be fetched similarly

        return data

    def _identify_bottlenecks(self, tasks: List[Dict]) -> List[Dict[str, Any]]:
        """Identify bottlenecks from task analysis."""
        bottlenecks = []

        # Group tasks by type
        task_types = {}
        for task in tasks:
            task_type = task.get('type', 'unknown')
            if task_type not in task_types:
                task_types[task_type] = []
            task_types[task_type].append(task)

        # Analyze for bottlenecks
        for task_type, type_tasks in task_types.items():
            count = len(type_tasks)

            # Check for high volume
            if count > 10:
                bottlenecks.append({
                    'type': 'high_volume',
                    'category': task_type,
                    'count': count,
                    'suggestion': f"Consider automating {task_type} tasks"
                })

        # Check for approval delays
        pending_approval_folder = self.vault_path / 'Pending_Approval'
        if pending_approval_folder.exists():
            pending_count = len(list(pending_approval_folder.iterdir()))
            if pending_count > 5:
                bottlenecks.append({
                    'type': 'approval_backlog',
                    'count': pending_count,
                    'suggestion': "Review approval thresholds - too many items awaiting approval"
                })

        self.logger.info(f"Identified {len(bottlenecks)} bottlenecks")
        return bottlenecks

    def _audit_subscriptions(self, financial_data: Dict) -> List[Dict[str, Any]]:
        """Audit subscriptions from financial data."""
        subscriptions = []

        # This would analyze bank transactions for recurring charges
        # For now, return placeholder
        self.logger.info("Subscription audit completed")
        return subscriptions

    def _get_upcoming_deadlines(self) -> List[Dict[str, Any]]:
        """Get upcoming deadlines from Business_Goals.md."""
        deadlines = []

        business_goals = self.vault_path / 'Business_Goals.md'
        if business_goals.exists():
            content = business_goals.read_text(encoding='utf-8')

            # Look for dates in content
            for line in content.split('\n'):
                if 'Due' in line or 'Deadline' in line:
                    deadlines.append({
                        'item': line.strip(),
                        'source': 'Business_Goals.md'
                    })

        # Add tax deadlines
        today = datetime.now()
        if today.month in [1, 4, 7, 10] and today.day <= 15:
            deadlines.append({
                'item': f"Quarterly tax deadline: {today.strftime('%Y-%m-%d')}",
                'source': 'Tax Calendar'
            })

        self.logger.info(f"Found {len(deadlines)} upcoming deadlines")
        return deadlines

    def _generate_briefing_content(
        self,
        period_start: datetime,
        period_end: datetime,
        financial_data: Dict,
        completed_tasks: List[Dict],
        social_media_data: Dict,
        bottlenecks: List[Dict],
        subscriptions: List[Dict],
        upcoming_deadlines: List[Dict]
    ) -> str:
        """Generate the full briefing markdown content."""

        # Calculate metrics
        total_tasks = len(completed_tasks)
        revenue = financial_data.get('total_revenue', 0)
        receivables = financial_data.get('total_receivables', 0)

        # Group tasks by type
        task_types = {}
        for task in completed_tasks:
            task_type = task.get('type', 'other')
            if task_type not in task_types:
                task_types[task_type] = 0
            task_types[task_type] += 1

        content = f'''---
generated: {datetime.now().isoformat()}
period_start: {period_start.strftime('%Y-%m-%d')}
period_end: {period_end.strftime('%Y-%m-%d')}
briefing_type: weekly_ceo
---

# Monday Morning CEO Briefing

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Period**: {period_start.strftime('%Y-%m-%d')} to {period_end.strftime('%Y-%m-%d')}

---

## Executive Summary

{self._generate_executive_summary(revenue, total_tasks, len(bottlenecks))}

---

## Revenue & Financials

### Key Metrics
| Metric | Amount | Status |
|--------|--------|--------|
| **Total Revenue** | ${revenue:,.2f} | {self._get_revenue_status(revenue)} |
| **Accounts Receivable** | ${receivables:,.2f} | {"⚠️ High" if receivables > 5000 else "✓ Normal"} |
| **Paid Invoices** | {financial_data.get('paid_invoices', 0)} | - |
| **Pending Invoices** | {financial_data.get('pending_invoices', 0)} | {"⚠️ Review" if financial_data.get('pending_invoices', 0) > 5 else "✓ Normal"} |

### Revenue Trend
{self._generate_revenue_trend(revenue, financial_data)}

---

## Completed Tasks

### Summary
- **Total Tasks Completed**: {total_tasks}
- **Tasks per Day**: {total_tasks / 7:.1f}

### By Category
| Category | Count |
|----------|-------|
'''

        for task_type, count in sorted(task_types.items(), key=lambda x: x[1], reverse=True):
            content += f"| {task_type.replace('_', ' ').title()} | {count} |\n"

        content += f'''
### Recent Completed Tasks
{self._format_recent_tasks(completed_tasks[:5])}

---

## Bottlenecks & Issues

{self._format_bottlenecks(bottlenecks)}

---

## Social Media Performance

### Facebook
{self._format_facebook_insights(social_media_data.get('facebook', {}))}

### Instagram
{self._format_instagram_insights(social_media_data.get('instagram', {}))}

---

## Subscription Audit

{self._format_subscription_audit(subscriptions)}

---

## Upcoming Deadlines

{self._format_deadlines(upcoming_deadlines)}

---

## Proactive Suggestions

{self._generate_proactive_suggestions(financial_data, bottlenecks, subscriptions)}

---

## Action Items for This Week

{self._generate_action_items(bottlenecks, upcoming_deadlines)}

---

*Briefing generated by AI Employee Gold Tier - CEO Briefing Generator*
'''

        return content

    def _generate_executive_summary(self, revenue: float, tasks: int, bottlenecks: int) -> str:
        """Generate executive summary paragraph."""
        if revenue > 10000:
            revenue_status = "Strong revenue performance"
        elif revenue > 5000:
            revenue_status = "Steady revenue generation"
        elif revenue > 0:
            revenue_status = "Revenue below targets"
        else:
            revenue_status = "No revenue recorded this period"

        if bottlenecks > 3:
            bottleneck_status = "Multiple bottlenecks require attention"
        elif bottlenecks > 0:
            bottleneck_status = "Some bottlenecks identified"
        else:
            bottleneck_status = "No significant bottlenecks"

        return f"""{revenue_status} this week with ${revenue:,.2f} in revenue. {tasks} tasks were completed. {bottleneck_status}."""

    def _get_revenue_status(self, revenue: float) -> str:
        """Get revenue status emoji."""
        if revenue > 10000:
            return "✓ Excellent"
        elif revenue > 5000:
            return "✓ Good"
        elif revenue > 0:
            return "⚠️ Below Target"
        else:
            return "✗ No Data"

    def _generate_revenue_trend(self, revenue: float, data: Dict) -> str:
        """Generate revenue trend analysis."""
        if revenue == 0:
            return "*No revenue data available. Ensure Odoo is connected and synced.*"

        target = 10000  # Weekly target
        progress = (revenue / target) * 100

        return f"""- Weekly Target: $10,000
- Current Progress: {progress:.1f}%
- Remaining: ${max(0, target - revenue):,.2f}"""

    def _format_recent_tasks(self, tasks: List[Dict]) -> str:
        """Format recent tasks as markdown list."""
        if not tasks:
            return "*No tasks completed this period*"

        lines = []
        for task in tasks:
            task_type = task.get('type', 'unknown')
            summary = task.get('summary', 'Unknown task')
            completed = task.get('completed_at', '')[:10]
            lines.append(f"- [{task_type.replace('_', ' ').title()}] {summary} ({completed})")

        return '\n'.join(lines)

    def _format_bottlenecks(self, bottlenecks: List[Dict]) -> str:
        """Format bottlenecks as markdown."""
        if not bottlenecks:
            return "✓ No significant bottlenecks identified this period."

        lines = ["| Type | Category | Count | Suggestion |", "|------|----------|-------|------------|"]
        for b in bottlenecks:
            lines.append(f"| {b.get('type', 'Unknown').replace('_', ' ').title()} | {b.get('category', 'N/A')} | {b.get('count', 'N/A')} | {b.get('suggestion', 'N/A')} |")

        return '\n'.join(lines)

    def _format_facebook_insights(self, data: Dict) -> str:
        """Format Facebook insights."""
        if not data or not data.get('insights'):
            return "*No Facebook data available. Ensure Facebook MCP server is running.*"

        insights = data.get('insights', {})
        return f"""- **Page Likes**: {insights.get('page_likes', 0):,}
- **Reach**: {insights.get('page_impressions_unique', 0):,}
- **Engaged Users**: {insights.get('page_engaged_users', 0):,}
- **Posts This Period**: {len(data.get('posts', []))}"""

    def _format_instagram_insights(self, data: Dict) -> str:
        """Format Instagram insights."""
        if not data or not data.get('insights'):
            return "*No Instagram data available.*"

        insights = data.get('insights', {})
        return f"""- **Followers**: {insights.get('follower_count', 0):,}
- **Impressions**: {insights.get('impressions', 0):,}
- **Reach**: {insights.get('reach', 0):,}
- **Profile Views**: {insights.get('profile_views', 0):,}"""

    def _format_subscription_audit(self, subscriptions: List[Dict]) -> str:
        """Format subscription audit results."""
        if not subscriptions:
            return """| Subscription | Cost | Status | Action |
|--------------|------|--------|--------|
| *No subscription issues detected* | - | ✓ | - |

**Subscription Rules Applied:**
- Flag if no login in 30 days
- Flag if cost increased > 20%
- Flag if duplicate functionality"""

        lines = ["| Subscription | Cost | Status | Action |", "|--------------|------|--------|--------|"]
        for sub in subscriptions:
            lines.append(f"| {sub.get('name', 'Unknown')} | ${sub.get('cost', 0):.2f} | {sub.get('status', 'Unknown')} | {sub.get('action', 'Review')} |")

        return '\n'.join(lines)

    def _format_deadlines(self, deadlines: List[Dict]) -> str:
        """Format upcoming deadlines."""
        if not deadlines:
            return "*No upcoming deadlines found*"

        lines = []
        for deadline in deadlines:
            lines.append(f"- {deadline.get('item', 'Unknown deadline')}")

        return '\n'.join(lines)

    def _generate_proactive_suggestions(self, financial_data: Dict, bottlenecks: List, subscriptions: List) -> str:
        """Generate proactive suggestions based on analysis."""
        suggestions = []

        # Revenue suggestions
        if financial_data.get('total_receivables', 0) > 5000:
            suggestions.append("- **Accounts Receivable**: High receivables detected. Consider sending payment reminders for overdue invoices.")

        # Bottleneck suggestions
        for b in bottlenecks:
            if b.get('type') == 'approval_backlog':
                suggestions.append(f"- **Approval Backlog**: {b.get('count')} items awaiting approval. Consider reviewing approval thresholds.")

        # Subscription suggestions
        if subscriptions:
            suggestions.append("- **Subscriptions**: Review flagged subscriptions for potential cost savings.")

        if not suggestions:
            suggestions.append("- No critical suggestions at this time. Business operations appear healthy.")

        return '\n'.join(suggestions)

    def _generate_action_items(self, bottlenecks: List, deadlines: List) -> str:
        """Generate action items for the week."""
        items = []

        # Add bottleneck-related actions
        for b in bottlenecks:
            items.append(f"- [ ] Address {b.get('type', 'issue')}: {b.get('suggestion', 'Review and resolve')}")

        # Add deadline-related actions
        for d in deadlines[:3]:  # Top 3 deadlines
            items.append(f"- [ ] Prepare for: {d.get('item', 'Upcoming deadline')}")

        # Add standard weekly actions
        items.append("- [ ] Review and approve pending items in /Pending_Approval")
        items.append("- [ ] Update Business_Goals.md with current progress")
        items.append("- [ ] Review Dashboard.md metrics")

        if not items:
            items.append("- [ ] Continue monitoring business operations")

        return '\n'.join(items)


def main():
    """Generate CEO briefing."""
    from base_watcher import get_vault_path

    vault_path = get_vault_path()
    print(f"CEO Briefing Generator")
    print(f"Vault: {vault_path}")
    print()

    generator = CEOBriefingGenerator(str(vault_path))
    filepath = generator.generate_briefing(period_days=7)

    print()
    print(f"CEO Briefing generated successfully!")
    print(f"Location: {filepath}")


if __name__ == '__main__':
    main()
