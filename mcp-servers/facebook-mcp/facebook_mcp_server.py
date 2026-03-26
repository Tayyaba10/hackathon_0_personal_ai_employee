"""
Facebook/Instagram MCP Server - Model Context Protocol server for Meta platforms.

This server provides tools for:
- Facebook Page posting and monitoring
- Instagram posting and monitoring
- Generating engagement summaries/insights

Gold Tier Feature: Social media automation for AI Employee

Note: Requires Facebook Page Access Token with appropriate permissions.
"""

import json
import logging
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import requests

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('FacebookMCP')


class FacebookClient:
    """Client for Facebook Graph API."""

    def __init__(self, access_token: str, page_id: str):
        """
        Initialize Facebook client.

        Args:
            access_token: Facebook Page Access Token
            page_id: Facebook Page ID
        """
        self.access_token = access_token
        self.page_id = page_id
        self.base_url = "https://graph.facebook.com/v18.0"
        self.session = requests.Session()

    def post_to_facebook(self, message: str, link: Optional[str] = None) -> Dict[str, Any]:
        """
        Post to Facebook Page.

        Args:
            message: Post message
            link: Optional link to share

        Returns:
            Post result with ID
        """
        endpoint = f"{self.base_url}/{self.page_id}/feed"
        params = {
            'message': message,
            'access_token': self.access_token
        }

        if link:
            params['link'] = link

        try:
            response = self.session.post(endpoint, params=params, timeout=30)
            response.raise_for_status()
            result = response.json()

            logger.info(f"Facebook post created: {result.get('id')}")
            return {
                'success': True,
                'post_id': result.get('id'),
                'message': message,
                'link': link
            }
        except Exception as e:
            logger.error(f"Error posting to Facebook: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def get_facebook_insights(self, days: int = 7) -> Dict[str, Any]:
        """
        Get Facebook Page insights.

        Args:
            days: Number of days to retrieve

        Returns:
            Insights data
        """
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        until = datetime.now().strftime('%Y-%m-%d')

        metrics = [
            'page_impressions_unique',
            'page_engaged_users',
            'page_post_engagements_unique',
            'page_likes',
            'page_follows'
        ]

        insights_data = {}

        for metric in metrics:
            endpoint = f"{self.base_url}/{self.page_id}/insights"
            params = {
                'metric': metric,
                'since': since,
                'until': until,
                'access_token': self.access_token
            }

            try:
                response = self.session.get(endpoint, params=params, timeout=30)
                response.raise_for_status()
                result = response.json()

                if 'data' in result and len(result['data']) > 0:
                    values = result['data'][0].get('values', [])
                    total = sum(v.get('value', 0) for v in values)
                    insights_data[metric] = total
            except Exception as e:
                logger.warning(f"Could not fetch metric {metric}: {e}")
                insights_data[metric] = 0

        # Get recent posts
        posts = self.get_recent_posts(days)

        return {
            'success': True,
            'period_days': days,
            'insights': insights_data,
            'posts': posts,
            'summary': self._generate_facebook_summary(insights_data, posts)
        }

    def get_recent_posts(self, days: int = 7, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent posts from Facebook Page.

        Args:
            days: Number of days to look back
            limit: Maximum number of posts

        Returns:
            List of posts
        """
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

        endpoint = f"{self.base_url}/{self.page_id}/posts"
        params = {
            'fields': 'message,created_time,permalink_url,shares,reactions.summary(true),comments.summary(true)',
            'since': since,
            'limit': limit,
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
                        'message': post.get('message', '')[:200],
                        'created_time': post.get('created_time'),
                        'permalink': post.get('permalink_url'),
                        'shares': post.get('shares', {}).get('count', 0),
                        'reactions': post.get('reactions', {}).get('summary', {}).get('total_count', 0),
                        'comments': post.get('comments', {}).get('summary', {}).get('total_count', 0)
                    })

            return posts
        except Exception as e:
            logger.error(f"Error fetching posts: {e}")
            return []

    def _generate_facebook_summary(self, insights: Dict, posts: List) -> str:
        """Generate human-readable summary."""
        lines = [
            f"Facebook Insights Summary",
            f"========================",
            f"",
            f"**Page Likes**: {insights.get('page_likes', 0):,}",
            f"**Page Follows**: {insights.get('page_follows', 0):,}",
            f"**Reach**: {insights.get('page_impressions_unique', 0):,}",
            f"**Engaged Users**: {insights.get('page_engaged_users', 0):,}",
            f"**Post Engagements**: {insights.get('page_post_engagements_unique', 0):,}",
            f"",
            f"**Recent Posts**: {len(posts)}",
        ]

        if posts:
            total_engagement = sum(p.get('reactions', 0) + p.get('comments', 0) + p.get('shares', 0) for p in posts)
            avg_engagement = total_engagement / len(posts)
            lines.extend([
                f"",
                f"**Average Engagement per Post**: {avg_engagement:.1f}",
                f"**Total Shares**: {sum(p.get('shares', 0) for p in posts)}",
            ])

        return '\n'.join(lines)


class InstagramClient:
    """Client for Instagram Graph API."""

    def __init__(self, access_token: str, instagram_business_account_id: str):
        """
        Initialize Instagram client.

        Args:
            access_token: Facebook Page Access Token (with Instagram permissions)
            instagram_business_account_id: Instagram Business Account ID
        """
        self.access_token = access_token
        self.instagram_business_account_id = instagram_business_account_id
        self.base_url = "https://graph.facebook.com/v18.0"
        self.session = requests.Session()

    def post_to_instagram(self, caption: str, image_url: str) -> Dict[str, Any]:
        """
        Post to Instagram.

        Note: Instagram requires an image URL (not local file) for the Graph API.
        For local files, you need to upload to a publicly accessible URL first.

        Args:
            caption: Post caption
            image_url: Public URL of the image

        Returns:
            Post result
        """
        # Step 1: Create media container
        endpoint = f"{self.base_url}/{self.instagram_business_account_id}/media"
        params = {
            'image_url': image_url,
            'caption': caption,
            'access_token': self.access_token
        }

        try:
            response = self.session.post(endpoint, params=params, timeout=30)
            response.raise_for_status()
            result = response.json()

            if 'id' not in result:
                return {
                    'success': False,
                    'error': 'Failed to create media container'
                }

            creation_id = result['id']
            logger.info(f"Instagram media container created: {creation_id}")

            # Step 2: Publish the media
            publish_endpoint = f"{self.base_url}/{self.instagram_business_account_id}/media_publish"
            publish_params = {
                'creation_id': creation_id,
                'access_token': self.access_token
            }

            publish_response = self.session.post(publish_endpoint, params=publish_params, timeout=30)
            publish_response.raise_for_status()
            publish_result = publish_response.json()

            logger.info(f"Instagram post published: {publish_result.get('id')}")

            return {
                'success': True,
                'post_id': publish_result.get('id'),
                'caption': caption,
                'image_url': image_url
            }

        except Exception as e:
            logger.error(f"Error posting to Instagram: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def get_instagram_insights(self, days: int = 7) -> Dict[str, Any]:
        """
        Get Instagram account insights.

        Args:
            days: Number of days to retrieve

        Returns:
            Insights data
        """
        metrics = [
            'follower_count',
            'impressions',
            'reach',
            'profile_views',
            'website_clicks'
        ]

        insights_data = {}

        for metric in metrics:
            endpoint = f"{self.base_url}/{self.instagram_business_account_id}/insights"
            params = {
                'metric': metric,
                'access_token': self.access_token
            }

            try:
                response = self.session.get(endpoint, params=params, timeout=30)
                response.raise_for_status()
                result = response.json()

                if 'data' in result and len(result['data']) > 0:
                    value = result['data'][0].get('values', [{}])
                    if value:
                        insights_data[metric] = value[-1].get('value', 0)
                    else:
                        insights_data[metric] = 0
                else:
                    insights_data[metric] = 0
            except Exception as e:
                logger.warning(f"Could not fetch Instagram metric {metric}: {e}")
                insights_data[metric] = 0

        # Get recent media
        media = self.get_recent_media(days)

        return {
            'success': True,
            'period_days': days,
            'insights': insights_data,
            'media': media,
            'summary': self._generate_instagram_summary(insights_data, media)
        }

    def get_recent_media(self, days: int = 7, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent Instagram media.

        Args:
            days: Number of days to look back
            limit: Maximum number of media items

        Returns:
            List of media items
        """
        endpoint = f"{self.base_url}/{self.instagram_business_account_id}/media"
        params = {
            'fields': 'caption,media_type,media_url,permalink,timestamp,like_count,comments_count',
            'limit': limit,
            'access_token': self.access_token
        }

        try:
            response = self.session.get(endpoint, params=params, timeout=30)
            response.raise_for_status()
            result = response.json()

            media_items = []
            if 'data' in result:
                for item in result['data']:
                    media_items.append({
                        'id': item.get('id'),
                        'caption': item.get('caption', '')[:200],
                        'media_type': item.get('media_type'),
                        'permalink': item.get('permalink'),
                        'timestamp': item.get('timestamp'),
                        'likes': item.get('like_count', 0),
                        'comments': item.get('comments_count', 0)
                    })

            return media_items
        except Exception as e:
            logger.error(f"Error fetching Instagram media: {e}")
            return []

    def _generate_instagram_summary(self, insights: Dict, media: List) -> str:
        """Generate human-readable summary."""
        lines = [
            f"Instagram Insights Summary",
            f"==========================",
            f"",
            f"**Followers**: {insights.get('follower_count', 0):,}",
            f"**Impressions**: {insights.get('impressions', 0):,}",
            f"**Reach**: {insights.get('reach', 0):,}",
            f"**Profile Views**: {insights.get('profile_views', 0):,}",
            f"**Website Clicks**: {insights.get('website_clicks', 0):,}",
            f"",
            f"**Recent Posts**: {len(media)}",
        ]

        if media:
            total_likes = sum(m.get('likes', 0) for m in media)
            total_comments = sum(m.get('comments', 0) for m in media)
            avg_likes = total_likes / len(media)
            avg_comments = total_comments / len(media)
            lines.extend([
                f"",
                f"**Average Likes per Post**: {avg_likes:.1f}",
                f"**Average Comments per Post**: {avg_comments:.1f}",
            ])

        return '\n'.join(lines)


class FacebookMCPServer:
    """HTTP server for Facebook/Instagram MCP tools."""

    def __init__(self, host: str = 'localhost', port: int = 8811):
        self.host = host
        self.port = port
        self.facebook_client: Optional[FacebookClient] = None
        self.instagram_client: Optional[InstagramClient] = None

        # Get configuration from environment
        self.access_token = os.getenv('FACEBOOK_ACCESS_TOKEN')
        self.page_id = os.getenv('FACEBOOK_PAGE_ID')
        self.instagram_account_id = os.getenv('INSTAGRAM_BUSINESS_ACCOUNT_ID')

    def initialize_clients(self):
        """Initialize Facebook and Instagram clients."""
        if not self.access_token or not self.page_id:
            logger.error("Missing FACEBOOK_ACCESS_TOKEN or FACEBOOK_PAGE_ID environment variables")
            return False

        try:
            self.facebook_client = FacebookClient(self.access_token, self.page_id)
            logger.info("Facebook client initialized")

            if self.instagram_account_id:
                self.instagram_client = InstagramClient(self.access_token, self.instagram_account_id)
                logger.info("Instagram client initialized")

            return True
        except Exception as e:
            logger.error(f"Failed to initialize clients: {e}")
            return False

    def handle_tool_call(self, tool: str, arguments: Dict) -> Dict[str, Any]:
        """
        Handle MCP tool call.

        Args:
            tool: Tool name
            arguments: Tool arguments

        Returns:
            Tool result
        """
        if not self.facebook_client:
            return {'success': False, 'error': 'Facebook client not initialized'}

        try:
            if tool == 'facebook_post':
                return self.facebook_client.post_to_facebook(
                    arguments.get('message', ''),
                    arguments.get('link')
                )

            elif tool == 'facebook_get_insights':
                return self.facebook_client.get_facebook_insights(
                    arguments.get('days', 7)
                )

            elif tool == 'facebook_get_recent_posts':
                return {
                    'success': True,
                    'posts': self.facebook_client.get_recent_posts(
                        arguments.get('days', 7),
                        arguments.get('limit', 10)
                    )
                }

            elif tool == 'instagram_post':
                if not self.instagram_client:
                    return {'success': False, 'error': 'Instagram client not initialized'}
                return self.instagram_client.post_to_instagram(
                    arguments.get('caption', ''),
                    arguments.get('image_url', '')
                )

            elif tool == 'instagram_get_insights':
                if not self.instagram_client:
                    return {'success': False, 'error': 'Instagram client not initialized'}
                return self.instagram_client.get_instagram_insights(
                    arguments.get('days', 7)
                )

            elif tool == 'instagram_get_recent_media':
                if not self.instagram_client:
                    return {'success': False, 'error': 'Instagram client not initialized'}
                return {
                    'success': True,
                    'media': self.instagram_client.get_recent_media(
                        arguments.get('days', 7),
                        arguments.get('limit', 10)
                    )
                }

            else:
                return {'success': False, 'error': f'Unknown tool: {tool}'}

        except Exception as e:
            logger.error(f"Error executing tool {tool}: {e}")
            return {'success': False, 'error': str(e)}


class MCPRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for MCP server."""

    server_instance: FacebookMCPServer = None

    def do_POST(self):
        """Handle POST requests (tool calls)."""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')

        try:
            request = json.loads(body)
            tool = request.get('tool')
            arguments = request.get('arguments', {})

            logger.info(f"Tool call: {tool}")

            result = self.server_instance.handle_tool_call(tool, arguments)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(result).encode('utf-8'))

        except Exception as e:
            logger.error(f"Error handling request: {e}")
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))

    def do_GET(self):
        """Handle GET requests (health check)."""
        parsed_path = urlparse(self.path)

        if parsed_path.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            response = {
                'status': 'healthy',
                'facebook_connected': self.server_instance.facebook_client is not None,
                'instagram_connected': self.server_instance.instagram_client is not None
            }
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        """Override to use our logger."""
        logger.info(f"{self.address_string()} - {format % args}")


def main():
    """Start the Facebook/Instagram MCP server."""
    import argparse

    parser = argparse.ArgumentParser(description='Facebook/Instagram MCP Server')
    parser.add_argument('--host', default='localhost', help='Host to bind to')
    parser.add_argument('--port', type=int, default=8811, help='Port to listen on')
    args = parser.parse_args()

    server = FacebookMCPServer(args.host, args.port)

    # Initialize clients
    if not server.initialize_clients():
        logger.error("Failed to initialize clients. Check environment variables.")
        logger.error("Required: FACEBOOK_ACCESS_TOKEN, FACEBOOK_PAGE_ID")
        logger.error("Optional: INSTAGRAM_BUSINESS_ACCOUNT_ID")
        sys.exit(1)

    # Start HTTP server
    httpd = HTTPServer((args.host, args.port), MCPRequestHandler)
    MCPRequestHandler.server_instance = server

    logger.info(f"Facebook/Instagram MCP Server started on http://{args.host}:{args.port}")
    logger.info("Available tools:")
    logger.info("  - facebook_post")
    logger.info("  - facebook_get_insights")
    logger.info("  - facebook_get_recent_posts")
    logger.info("  - instagram_post (if INSTAGRAM_BUSINESS_ACCOUNT_ID set)")
    logger.info("  - instagram_get_insights (if INSTAGRAM_BUSINESS_ACCOUNT_ID set)")
    logger.info("  - instagram_get_recent_media (if INSTAGRAM_BUSINESS_ACCOUNT_ID set)")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        httpd.shutdown()


if __name__ == '__main__':
    main()
