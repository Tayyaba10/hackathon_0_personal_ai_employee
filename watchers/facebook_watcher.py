"""
Facebook Watcher - Monitor Facebook Page for posts, comments, and mentions.

Gold Tier Feature: Social media monitoring for AI Employee

This watcher:
1. Monitors Facebook Page for new posts and comments
2. Detects keywords indicating customer inquiries
3. Creates action files in Needs_Action folder
4. Generates engagement summaries

Note: Requires Facebook Page Access Token with appropriate permissions.
"""

import os
import sys
import time
import logging
import requests
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

# Add parent directory to path for base_watcher
sys.path.insert(0, str(Path(__file__).parent))
from base_watcher import BaseWatcher, get_vault_path


class FacebookWatcher(BaseWatcher):
    """Watcher for Facebook Page activity."""

    def __init__(self, vault_path: str, check_interval: int = 300):
        """
        Initialize Facebook Watcher.

        Args:
            vault_path: Path to Obsidian vault
            check_interval: How often to check (seconds, default 5 min)
        """
        super().__init__(vault_path, check_interval)

        # Facebook configuration
        self.access_token = os.getenv('FACEBOOK_ACCESS_TOKEN')
        self.page_id = os.getenv('FACEBOOK_PAGE_ID')
        self.base_url = "https://graph.facebook.com/v18.0"

        # Keywords that indicate action needed
        self.action_keywords = [
            'question', 'help', 'support', 'issue', 'problem',
            'complaint', 'refund', 'cancel', 'urgent', 'asap',
            'invoice', 'payment', 'order', 'purchase', 'buy',
            'price', 'cost', 'how much', 'when', 'where'
        ]

        # Track processed items
        self.processed_posts = set()
        self.processed_comments = set()

        # Session for API calls
        self.session = requests.Session()

        # Validate configuration
        if not self.access_token or not self.page_id:
            self.logger.warning(
                "FACEBOOK_ACCESS_TOKEN or FACEBOOK_PAGE_ID not set. "
                "Facebook Watcher will not function."
            )

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new Facebook activity.

        Returns:
            List of posts/comments needing action
        """
        items = []

        if not self.access_token or not self.page_id:
            return items

        try:
            # Get recent posts
            posts = self._get_recent_posts()
            for post in posts:
                if post['id'] not in self.processed_posts:
                    self.processed_posts.add(post['id'])
                    items.append({
                        'type': 'post',
                        'data': post
                    })

            # Get recent comments
            comments = self._get_recent_comments()
            for comment in comments:
                if comment['id'] not in self.processed_comments:
                    self.processed_comments.add(comment['id'])
                    items.append({
                        'type': 'comment',
                        'data': comment
                    })

        except Exception as e:
            self.logger.error(f"Error checking Facebook updates: {e}")

        return items

    def _get_recent_posts(self, days: int = 1) -> List[Dict[str, Any]]:
        """Get recent posts from Facebook Page."""
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

        endpoint = f"{self.base_url}/{self.page_id}/feed"
        params = {
            'fields': 'id,message,created_time,permalink_url,shares,reactions.summary(true),comments.summary(true)',
            'since': since,
            'limit': 25,
            'access_token': self.access_token
        }

        try:
            response = self.session.get(endpoint, params=params, timeout=30)
            response.raise_for_status()
            result = response.json()

            posts = []
            if 'data' in result:
                for post in result['data']:
                    posts.append({
                        'id': post.get('id'),
                        'message': post.get('message', ''),
                        'created_time': post.get('created_time'),
                        'permalink': post.get('permalink_url'),
                        'shares': post.get('shares', {}).get('count', 0),
                        'reactions': post.get('reactions', {}).get('summary', {}).get('total_count', 0),
                        'comments_count': post.get('comments', {}).get('summary', {}).get('total_count', 0)
                    })

            return posts
        except Exception as e:
            self.logger.error(f"Error fetching posts: {e}")
            return []

    def _get_recent_comments(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get recent comments on Page posts."""
        since = (datetime.now() - timedelta(hours=hours)).strftime('%Y-%m-%dT%H:%M:%S')

        # Get comments on all page posts
        endpoint = f"{self.base_url}/{self.page_id}/comments"
        params = {
            'fields': 'id,from,message,created_time,permalink_url,like_count',
            'since': since,
            'limit': 50,
            'access_token': self.access_token
        }

        try:
            response = self.session.get(endpoint, params=params, timeout=30)
            response.raise_for_status()
            result = response.json()

            comments = []
            if 'data' in result:
                for comment in result['data']:
                    comments.append({
                        'id': comment.get('id'),
                        'from': comment.get('from', {}).get('name', 'Unknown'),
                        'message': comment.get('message', ''),
                        'created_time': comment.get('created_time'),
                        'permalink': comment.get('permalink_url'),
                        'likes': comment.get('like_count', 0)
                    })

            return comments
        except Exception as e:
            self.logger.error(f"Error fetching comments: {e}")
            return []

    def _needs_action(self, text: str) -> bool:
        """Check if text contains action keywords."""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.action_keywords)

    def create_action_file(self, item) -> Path:
        """
        Create markdown action file for Facebook item.

        Args:
            item: Item dictionary with type and data

        Returns:
            Path to created action file
        """
        item_type = item['type']
        data = item['data']
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        if item_type == 'post':
            # Create file for new post (for monitoring engagement)
            filepath = self.needs_action / f'FACEBOOK_POST_{timestamp}.md'
            content = self._create_post_action_file(data)
        elif item_type == 'comment':
            # Create file for comment needing response
            filepath = self.needs_action / f'FACEBOOK_COMMENT_{timestamp}.md'
            content = self._create_comment_action_file(data)
        else:
            filepath = self.needs_action / f'FACEBOOK_UNKNOWN_{timestamp}.md'
            content = f"Unknown Facebook item type: {item_type}"

        filepath.write_text(content, encoding='utf-8')
        return filepath

    def _create_post_action_file(self, data: Dict) -> str:
        """Create action file content for Facebook post."""
        return f'''---
type: facebook_post
platform: Facebook
post_id: {data.get('id', 'unknown')}
created: {datetime.now().isoformat()}
post_time: {data.get('created_time', 'unknown')}
reactions: {data.get('reactions', 0)}
shares: {data.get('shares', 0)}
comments: {data.get('comments_count', 0)}
status: monitoring
---

# Facebook Post Monitoring

## Post Details
- **Post ID**: {data.get('id', 'unknown')}
- **Posted**: {data.get('created_time', 'unknown')}
- **Link**: {data.get('permalink', 'N/A')}

## Content
{data.get('message', 'No message')}

## Engagement Metrics
- **Reactions**: {data.get('reactions', 0)}
- **Shares**: {data.get('shares', 0)}
- **Comments**: {data.get('comments_count', 0)}

## Suggested Actions
- [ ] Review engagement metrics
- [ ] Respond to comments if needed
- [ ] Consider boosting post if high engagement
- [ ] Log metrics in Social_Media folder

## Notes
*This post was automatically detected by Facebook Watcher*
'''

    def _create_comment_action_file(self, data: Dict) -> str:
        """Create action file content for Facebook comment."""
        needs_response = self._needs_action(data.get('message', ''))

        return f'''---
type: facebook_comment
platform: Facebook
comment_id: {data.get('id', 'unknown')}
from: {data.get('from', 'Unknown')}
created: {datetime.now().isoformat()}
comment_time: {data.get('created_time', 'unknown')}
likes: {data.get('likes', 0)}
needs_response: {needs_response}
status: pending
---

# Facebook Comment Requiring Attention

## Comment Details
- **Comment ID**: {data.get('id', 'unknown')}
- **From**: {data.get('from', 'Unknown')}
- **Time**: {data.get('created_time', 'unknown')}
- **Link**: {data.get('permalink', 'N/A')}
- **Likes**: {data.get('likes', 0)}

## Comment Content
{data.get('message', 'No message')}

## Action Required
{"**Yes** - Comment contains action keywords" if needs_response else "**No** - Routine comment"}

## Suggested Actions
- [ ] Review comment content
- [ ] {"" if needs_response else "No immediate action needed"}
- [ ] Respond via Facebook Page if needed
- [ ] Escalate to human if sensitive topic

## Response Draft
{self._generate_response_suggestion(data.get('message', ''))}

---
*This comment was automatically detected by Facebook Watcher*
'''

    def _generate_response_suggestion(self, message: str) -> str:
        """Generate suggested response based on comment content."""
        message_lower = message.lower()

        if any(word in message_lower for word in ['question', 'how', 'what', 'when', 'where']):
            return "> Thank you for your question! We appreciate your interest. Let us get back to you with a detailed answer shortly."

        elif any(word in message_lower for word in ['help', 'support', 'issue', 'problem']):
            return "> We're sorry to hear you're experiencing issues. Our team is here to help. Could you please send us a private message with more details?"

        elif any(word in message_lower for word in ['complaint', 'refund', 'cancel']):
            return "> We sincerely apologize for any inconvenience. We take all feedback seriously. Please send us a private message so we can resolve this for you."

        elif any(word in message_lower for word in ['price', 'cost', 'how much', 'buy', 'purchase']):
            return "> Thank you for your interest! Please check our website or send us a message for detailed pricing information. We'd be happy to help you with your purchase."

        else:
            return "> Thank you for your comment! We appreciate your engagement with our page."

    def run(self):
        """Main run loop with enhanced logging."""
        self.logger.info(f'Starting Facebook Watcher')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        self.logger.info(f'Page ID: {self.page_id}')

        if not self.access_token or not self.page_id:
            self.logger.error(
                'Facebook Watcher cannot run without FACEBOOK_ACCESS_TOKEN and FACEBOOK_PAGE_ID. '
                'Please set these environment variables.'
            )
            self.logger.info('Watcher will run in demo mode (no actual Facebook calls)')

        try:
            while True:
                try:
                    items = self.check_for_updates()
                    if items:
                        self.logger.info(f'Found {len(items)} new Facebook item(s)')
                        for item in items:
                            try:
                                action_file = self.create_action_file(item)
                                self.logger.info(f'Created action file: {action_file.name}')
                            except Exception as e:
                                self.logger.error(f'Error creating action file: {e}')
                    else:
                        self.logger.debug('No new Facebook items')
                except Exception as e:
                    self.logger.error(f'Error checking for updates: {e}')

                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.logger.info('Facebook Watcher stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise


def main():
    """Run Facebook Watcher."""
    vault_path = get_vault_path()
    print(f"Facebook Watcher starting...")
    print(f"Vault path: {vault_path}")
    print(f"Check interval: 300 seconds (5 minutes)")
    print()
    print("Press Ctrl+C to stop")
    print()

    watcher = FacebookWatcher(str(vault_path))
    watcher.run()


if __name__ == '__main__':
    main()
