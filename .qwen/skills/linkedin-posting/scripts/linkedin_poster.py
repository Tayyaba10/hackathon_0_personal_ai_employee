#!/usr/bin/env python3
"""
LinkedIn Poster - Automated LinkedIn posting for business promotion.

This script uses Playwright to automate LinkedIn posting.
It supports both immediate posting and scheduled posts.

Silver Tier Deliverable: LinkedIn auto-posting for business/sales

Usage:
    python linkedin_poster.py --content "Your post content here"
    python linkedin_poster.py --schedule "2026-03-04T09:00:00" --content "..."
"""

import os
import json
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict

# Try to import Playwright
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Installing Playwright...")
    import subprocess
    subprocess.check_call(["pip", "install", "playwright"])
    subprocess.check_call(["playwright", "install", "chromium"])
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout


class LinkedInPoster:
    """
    Automates LinkedIn posting using Playwright.
    
    Usage:
        poster = LinkedInPoster(session_path='/path/to/session')
        poster.post("Your content here")
    """
    
    def __init__(self, vault_path: Optional[str] = None, session_path: Optional[str] = None):
        """
        Initialize the LinkedIn poster.
        
        Args:
            vault_path: Path to the Obsidian vault (for storing posts/logs)
            session_path: Path to store browser session data
        """
        if vault_path:
            self.vault_path = Path(vault_path)
        else:
            from base_watcher import get_vault_path
            self.vault_path = get_vault_path()
        
        # Session path for persistent browser context
        if session_path:
            self.session_path = Path(session_path)
        else:
            self.session_path = self.vault_path.parent / '.linkedin_session'
        
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Paths
        self.posts_folder = self.vault_path / 'LinkedIn_Posts'
        self.logs_folder = self.vault_path / 'Logs'
        self.posts_folder.mkdir(parents=True, exist_ok=True)
        self.logs_folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        import logging
        log_file = self.logs_folder / f'linkedin_{datetime.now().strftime("%Y-%m-%d")}.log'
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('LinkedInPoster')
        
        self.logger.info(f'LinkedIn Poster initialized')
        self.logger.info(f'Session path: {self.session_path}')
    
    def _ensure_logged_in(self, page) -> bool:
        """Check if logged in to LinkedIn, return True if authenticated."""
        try:
            # Check if we're on feed page (logged in)
            page.wait_for_url('https://www.linkedin.com/feed*', timeout=5000)
            return True
        except PlaywrightTimeout:
            pass
        
        # Check if on login page
        if 'login' in page.url:
            self.logger.warning('Not logged in to LinkedIn')
            return False
        
        # Navigate to LinkedIn
        page.goto('https://www.linkedin.com', timeout=30000)
        
        try:
            page.wait_for_url('https://www.linkedin.com/feed*', timeout=10000)
            return True
        except PlaywrightTimeout:
            return False
    
    def login(self):
        """
        Interactive login to LinkedIn.
        
        Opens browser for manual login, then saves session.
        """
        print("\n🔐 LinkedIn Login")
        print("Opening browser for manual authentication...")
        print("Please log in to LinkedIn, then close the browser.\n")
        
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                user_data_dir=str(self.session_path),
                headless=False,  # Visible browser for login
                args=['--disable-blink-features=AutomationControlled']
            )
            
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto('https://www.linkedin.com')
            
            # Wait for user to log in and navigate to feed
            print("Waiting for login... (will timeout in 5 minutes)")
            try:
                page.wait_for_url('https://www.linkedin.com/feed*', timeout=300000)
                print("\n✓ Login successful!")
                print("✓ Session saved for future automated posts")
            except PlaywrightTimeout:
                print("\n⚠ Login timeout. Please run again.")
            
            browser.close()
    
    def post(self, content: str, image_path: Optional[str] = None) -> Dict:
        """
        Create a post on LinkedIn.
        
        Args:
            content: Post content (text)
            image_path: Optional path to image to attach
            
        Returns:
            Dict with post result
        """
        result = {
            'success': False,
            'posted_at': None,
            'error': None,
            'content_preview': content[:100]
        }
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn
                self.logger.info('Navigating to LinkedIn...')
                page.goto('https://www.linkedin.com', timeout=30000)
                
                # Wait for feed to load
                try:
                    page.wait_for_selector('[data-id="gh-fed-feed"]', timeout=10000)
                except PlaywrightTimeout:
                    # Try alternative selector
                    try:
                        page.wait_for_selector('.feed-shared-update-v2', timeout=5000)
                    except PlaywrightTimeout:
                        self.logger.error('Could not find feed. May need to re-login.')
                        result['error'] = 'Not logged in. Run with --login first.'
                        browser.close()
                        return result
                
                # Click on "Start a post"
                self.logger.info('Clicking "Start a post"...')
                try:
                    # Try multiple selectors for the post button
                    post_selectors = [
                        '[data-id="gh-fed-feed-cta"]',
                        'button:has-text("Start a post")',
                        '.share-box-feed-entry__trigger'
                    ]
                    
                    clicked = False
                    for selector in post_selectors:
                        try:
                            post_button = page.query_selector(selector)
                            if post_button:
                                post_button.click()
                                clicked = True
                                break
                        except Exception:
                            continue
                    
                    if not clicked:
                        raise Exception('Could not find post button')
                    
                    # Wait for post dialog
                    page.wait_for_selector('[role="dialog"]', timeout=5000)
                    
                except Exception as e:
                    self.logger.error(f'Could not open post dialog: {e}')
                    result['error'] = f'Could not open post dialog: {e}'
                    browser.close()
                    return result
                
                # Wait for text area
                page.wait_for_timeout(1000)
                
                # Find and fill the text area
                self.logger.info('Entering post content...')
                try:
                    # LinkedIn uses a contenteditable div
                    text_area = page.query_selector('[role="textbox"][contenteditable="true"]')
                    if text_area:
                        text_area.fill(content)
                    else:
                        # Fallback: try keyboard input
                        page.keyboard.type(content)
                except Exception as e:
                    self.logger.error(f'Could not enter content: {e}')
                    result['error'] = f'Could not enter content: {e}'
                    browser.close()
                    return result
                
                # Add image if provided
                if image_path:
                    self.logger.info(f'Attaching image: {image_path}')
                    try:
                        # Click media button
                        media_button = page.query_selector('input[type="file"]')
                        if media_button:
                            media_button.set_input_files(image_path)
                    except Exception as e:
                        self.logger.warning(f'Could not attach image: {e}')
                
                # Click Post button
                self.logger.info('Clicking "Post"...')
                try:
                    post_button = page.query_selector('button:has-text("Post")')
                    if post_button:
                        post_button.click()
                        page.wait_for_timeout(2000)
                        
                        result['success'] = True
                        result['posted_at'] = datetime.now().isoformat()
                        self.logger.info('Post published successfully!')
                    else:
                        result['error'] = 'Could not find Post button'
                except Exception as e:
                    result['error'] = f'Could not click Post button: {e}'
                
                browser.close()
                
        except Exception as e:
            self.logger.error(f'Error posting to LinkedIn: {e}')
            result['error'] = str(e)
        
        # Save post record
        if result['success']:
            self._save_post_record(content, result)
        
        return result
    
    def _save_post_record(self, content: str, result: Dict):
        """Save a record of the posted content."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        post_file = self.posts_folder / f'POST_{timestamp}.md'
        
        post_content = f'''---
posted_at: {result['posted_at']}
status: published
platform: linkedin
---

# LinkedIn Post

## Content
{content}

## Result
- **Success**: {result['success']}
- **Posted At**: {result['posted_at']}

---
*Generated by LinkedInPoster v0.1 (Silver Tier)*
'''
        post_file.write_text(post_content)
        self.logger.info(f'Post record saved: {post_file}')
    
    def schedule_post(self, content: str, schedule_time: datetime, 
                     image_path: Optional[str] = None) -> Dict:
        """
        Schedule a post for future publishing.
        
        For Silver tier, this creates an approval file that will be
        processed by the orchestrator at the scheduled time.
        
        Args:
            content: Post content
            schedule_time: When to post
            image_path: Optional image path
            
        Returns:
            Dict with schedule result
        """
        timestamp = datetime.now().isoformat()
        schedule_str = schedule_time.strftime('%Y-%m-%dT%H:%M:%S')
        
        # Create approval/schedule file
        pending_folder = self.vault_path / 'Pending_Approval'
        pending_folder.mkdir(parents=True, exist_ok=True)
        
        filename = f"LINKEDIN_POST_{schedule_time.strftime('%Y%m%d_%H%M')}.md"
        filepath = pending_folder / filename
        
        # Truncate content for preview
        preview = content[:200] + '...' if len(content) > 200 else content
        
        file_content = f'''---
type: scheduled_linkedin_post
action: linkedin_post
content: |
{chr(10).join("  " + line for line in content.split(chr(10)))}
scheduled_time: {schedule_str}
created_at: {timestamp}
status: pending_approval
image: {image_path or 'none'}
---

# Scheduled LinkedIn Post

## Post Details
- **Scheduled For**: {schedule_time.strftime('%B %d, %Y at %I:%M %p')}
- **Created**: {timestamp}
- **Status**: Pending Approval

## Content
{content}

## To Approve
1. Review the post content above
2. Move this file to /Approved folder to schedule
3. Move to /Rejected to cancel

## Notes
- Best posting times: Tuesday-Thursday, 9-11 AM
- Posts should be under 1,300 characters for optimal engagement
- Include 3-5 relevant hashtags

---
*Generated by LinkedInPoster v0.1 (Silver Tier)*
'''
        
        filepath.write_text(file_content)
        self.logger.info(f'Scheduled post file created: {filepath}')
        
        return {
            'success': True,
            'scheduled_for': schedule_str,
            'file': str(filepath),
            'status': 'pending_approval'
        }


def main():
    """Main entry point for LinkedIn posting."""
    parser = argparse.ArgumentParser(description='LinkedIn Poster')
    parser.add_argument('--login', action='store_true', help='Login to LinkedIn')
    parser.add_argument('--content', type=str, help='Post content')
    parser.add_argument('--schedule', type=str, help='Schedule time (ISO format: 2026-03-04T09:00:00)')
    parser.add_argument('--image', type=str, help='Path to image to attach')
    parser.add_argument('--vault', type=str, help='Path to Obsidian vault')
    
    args = parser.parse_args()
    
    poster = LinkedInPoster(vault_path=args.vault)
    
    if args.login:
        poster.login()
        return
    
    if not args.content:
        print("Error: --content is required (unless using --login)")
        parser.print_help()
        return
    
    if args.schedule:
        # Schedule for later
        try:
            schedule_time = datetime.fromisoformat(args.schedule)
            result = poster.schedule_post(args.content, schedule_time, args.image)
        except ValueError as e:
            print(f"Invalid schedule format. Use ISO format: 2026-03-04T09:00:00")
            return
    else:
        # Post immediately
        print(f"Posting to LinkedIn...")
        result = poster.post(args.content, args.image)
    
    # Print result
    if result.get('success'):
        print(f"\n✓ Success!")
        if 'posted_at' in result:
            print(f"  Posted at: {result['posted_at']}")
        if 'scheduled_for' in result:
            print(f"  Scheduled for: {result['scheduled_for']}")
            print(f"  File: {result['file']}")
    else:
        print(f"\n✗ Failed: {result.get('error', 'Unknown error')}")


if __name__ == '__main__':
    main()
