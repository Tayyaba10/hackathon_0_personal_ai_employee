#!/usr/bin/env python3
"""
Email MCP Server - Gmail Integration

Provides email capabilities for the AI Employee:
- Send emails
- Create drafts
- Search and read emails
- Reply and forward

Usage:
    python email_mcp_server.py --port 8809
"""

import os
import json
import base64
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Optional

from flask import Flask, request, jsonify
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Import authorization module
from authorize import SCOPES, TOKEN_FILE, CREDENTIALS_FILE


app = Flask(__name__)

# Global variables
service = None
creds = None


def get_gmail_service():
    """Get authenticated Gmail service."""
    global service, creds

    # Always reinitialize to ensure fresh credentials
    service = None
    
    if not TOKEN_FILE.exists():
        raise Exception(f"Not authorized. Token file not found: {TOKEN_FILE}")

    try:
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

        if not creds.valid:
            if creds.expired and creds.refresh_token:
                from google.auth.transport.requests import Request
                creds.refresh(Request())
                with open(TOKEN_FILE, 'w') as f:
                    f.write(creds.to_json())
                print("Credentials refreshed")
            else:
                raise Exception("Invalid credentials. Run authorize.py again.")

        print(f"Building Gmail service with scopes: {SCOPES}")
        # Use static_discovery=False for better compatibility
        service = build('gmail', 'v1', credentials=creds, cache_discovery=False, static_discovery=False)
        print("Gmail service built successfully")
        
        return service
    except Exception as e:
        print(f"Failed to build Gmail service: {e}")
        raise


def _create_message(sender: str, to: str, subject: str, body: str, 
                   cc: List[str] = None, attachments: List[str] = None) -> Dict:
    """Create a MIME message for sending."""
    import mimetypes
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    from email.mime.base import MIMEBase
    from email import encoders
    
    message = MIMEMultipart()
    message['to'] = to
    message['from'] = sender
    message['subject'] = subject
    
    if cc:
        message['cc'] = ', '.join(cc)
    
    message.attach(MIMEText(body, 'plain'))
    
    # Add attachments
    if attachments:
        for file_path in attachments:
            try:
                part = MIMEBase('application', "octet-stream")
                with open(file_path, 'rb') as f:
                    part.set_payload(f.read())
                encoders.encode_base64(part)
                filename = os.path.basename(file_path)
                part.add_header('Content-Disposition',
                              f'attachment; filename="{filename}"')
                message.attach(part)
            except Exception as e:
                raise Exception(f"Failed to attach {file_path}: {e}")
    
    return {'raw': base64.urlsafe_b64encode(message.as_bytes()).decode()}


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


@app.route('/tools', methods=['GET'])
def list_tools():
    """List available email tools."""
    tools = {
        'tools': [
            {
                'name': 'email_send',
                'description': 'Send an email immediately',
                'parameters': {
                    'to': 'string (required)',
                    'subject': 'string (required)',
                    'body': 'string (required)',
                    'cc': 'array of strings (optional)',
                    'attachments': 'array of file paths (optional)'
                }
            },
            {
                'name': 'email_draft',
                'description': 'Create a draft email',
                'parameters': {
                    'to': 'string (required)',
                    'subject': 'string (required)',
                    'body': 'string (required)',
                    'attachments': 'array of file paths (optional)'
                }
            },
            {
                'name': 'email_search',
                'description': 'Search emails in Gmail',
                'parameters': {
                    'query': 'string (required) - Gmail search query',
                    'maxResults': 'number (optional, default 10)'
                }
            },
            {
                'name': 'email_read',
                'description': 'Read email content by ID',
                'parameters': {
                    'messageId': 'string (required)'
                }
            },
            {
                'name': 'email_mark_read',
                'description': 'Mark emails as read',
                'parameters': {
                    'messageIds': 'array of message IDs (required)'
                }
            },
            {
                'name': 'email_reply',
                'description': 'Reply to an email',
                'parameters': {
                    'messageId': 'string (required)',
                    'body': 'string (required)',
                    'send': 'boolean (optional, default true)'
                }
            },
            {
                'name': 'email_forward',
                'description': 'Forward an email',
                'parameters': {
                    'messageId': 'string (required)',
                    'to': 'array of emails (required)',
                    'body': 'string (optional)'
                }
            },
            {
                'name': 'email_list_labels',
                'description': 'List Gmail labels',
                'parameters': {}
            },
            {
                'name': 'email_add_label',
                'description': 'Add label to an email',
                'parameters': {
                    'messageId': 'string (required)',
                    'labelName': 'string (required)'
                }
            }
        ]
    }
    return jsonify(tools)


@app.route('/call', methods=['POST'])
def call_tool():
    """Call an email tool."""
    try:
        data = request.json
        tool_name = data.get('tool')
        arguments = data.get('arguments', {})
        
        if not tool_name:
            return jsonify({'error': 'Tool name required'}), 400
        
        # Route to appropriate handler
        handlers = {
            'email_send': handle_send,
            'email_draft': handle_draft,
            'email_search': handle_search,
            'email_read': handle_read,
            'email_mark_read': handle_mark_read,
            'email_reply': handle_reply,
            'email_forward': handle_forward,
            'email_list_labels': handle_list_labels,
            'email_add_label': handle_add_label,
        }
        
        handler = handlers.get(tool_name)
        if not handler:
            return jsonify({'error': f'Unknown tool: {tool_name}'}), 400
        
        result = handler(arguments)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def handle_send(args: Dict) -> Dict:
    """Send an email using direct HTTP request to Gmail API."""
    to = args.get('to')
    subject = args.get('subject')
    body = args.get('body')
    cc = args.get('cc', [])
    attachments = args.get('attachments', [])

    if not all([to, subject, body]):
        raise ValueError("Missing required fields: to, subject, body")

    try:
        # Get credentials
        if not TOKEN_FILE.exists():
            raise Exception(f"Token file not found: {TOKEN_FILE}")
        
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
        
        # Refresh if needed and ensure we have a valid token
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                from google.auth.transport.requests import Request
                print("Refreshing expired credentials...")
                creds.refresh(Request())
                # Save refreshed token
                with open(TOKEN_FILE, 'w') as f:
                    f.write(creds.to_json())
                print("Credentials refreshed successfully")
            else:
                raise Exception("Invalid credentials - no refresh token available. Run authorize.py again.")
        
        # Ensure token is available
        if not creds.token:
            raise Exception("No access token available after refresh")
        
        print(f"Using access token: {creds.token[:20]}...")
        
        # # Get sender email from OAuth token
        import requests as req
        # userinfo_resp = req.get(
        #     'https://www.googleapis.com/oauth2/v2/userinfo',
        #     headers={'Authorization': f'Bearer {creds.token}'}
        # )
        # print(f"Userinfo response status: {userinfo_resp.status_code}")
        
        # if userinfo_resp.status_code == 200:
        #     sender = userinfo_resp.json().get('email')
        #     print(f"Authenticated as: {sender}")
        # else:
        #     print(f"Userinfo error: {userinfo_resp.text}")
        #     raise Exception(f"Failed to get user info: {userinfo_resp.status_code}")
        
        # Build Gmail service
        gmail_service = build('gmail', 'v1', credentials=creds)

        # Get sender email from Gmail profile
        profile = gmail_service.users().getProfile(userId='me').execute()
        sender = profile['emailAddress']
        
        # Create MIME message
        message = _create_message(sender, to, subject, body, cc, attachments)
        
        # Send via direct HTTP POST to Gmail API
        send_url = 'https://gmail.googleapis.com/gmail/v1/users/me/messages/send'
        headers = {
            'Authorization': f'Bearer {creds.token}',
            'Content-Type': 'application/json'
        }
        
        print(f"Sending email to {to}...")
        resp = req.post(send_url, headers=headers, json=message, timeout=30)
        print(f"Gmail API response: {resp.status_code}")
        
        if resp.status_code == 200:
            result = resp.json()
            return {
                'success': True,
                'messageId': result.get('id'),
                'threadId': result.get('threadId'),
                'status': 'sent'
            }
        else:
            print(f"Error response: {resp.text}")
            raise Exception(f"Gmail API error ({resp.status_code}): {resp.text}")
            
    except Exception as e:
        import traceback
        error_msg = f"Failed to send email: {str(e)}"
        print(f"ERROR: {error_msg}")
        print(traceback.format_exc())
        raise Exception(error_msg)


def handle_draft(args: Dict) -> Dict:
    """Create a draft email."""
    to = args.get('to')
    subject = args.get('subject')
    body = args.get('body')
    attachments = args.get('attachments', [])
    
    if not all([to, subject, body]):
        raise ValueError("Missing required fields: to, subject, body")
    
    gmail_service = get_gmail_service()
    profile = gmail_service.users().getProfile().execute()
    sender = profile['emailAddress']
    
    message = _create_message(sender, to, subject, body, attachments=attachments)
    draft = gmail_service.users().drafts().create(userId='me', body={
        'message': message
    }).execute()
    
    return {
        'success': True,
        'draftId': draft['id'],
        'messageId': draft['message']['id'],
        'status': 'draft_created'
    }


def handle_search(args: Dict) -> Dict:
    """Search emails."""
    query = args.get('query', '')
    max_results = args.get('maxResults', 10)
    
    gmail_service = get_gmail_service()
    results = gmail_service.users().messages().list(
        userId='me',
        q=query,
        maxResults=max_results
    ).execute()
    
    messages = results.get('messages', [])
    
    # Get basic info for each message
    email_list = []
    for msg in messages:
        msg_detail = gmail_service.users().messages().get(
            userId='me',
            id=msg['id'],
            format='metadata',
            metadataHeaders=['From', 'To', 'Subject', 'Date']
        ).execute()
        
        headers = {h['name']: h['value'] for h in msg_detail['payload']['headers']}
        email_list.append({
            'id': msg['id'],
            'threadId': msg_detail.get('threadId'),
            'from': headers.get('From', ''),
            'to': headers.get('To', ''),
            'subject': headers.get('Subject', ''),
            'date': headers.get('Date', '')
        })
    
    return {
        'success': True,
        'count': len(email_list),
        'messages': email_list
    }


def handle_read(args: Dict) -> Dict:
    """Read email content."""
    message_id = args.get('messageId')
    
    if not message_id:
        raise ValueError("messageId required")
    
    gmail_service = get_gmail_service()
    message = gmail_service.users().messages().get(
        userId='me',
        id=message_id,
        format='full'
    ).execute()
    
    # Extract headers
    headers = {h['name']: h['value'] for h in message['payload']['headers']}
    
    # Extract body
    body = ''
    if 'parts' in message['payload']:
        for part in message['payload']['parts']:
            if part['mimeType'] == 'text/plain' and 'data' in part['body']:
                body = base64.urlsafe_b64decode(part['body']['data']).decode()
                break
    elif 'body' in message['payload'] and 'data' in message['payload']['body']:
        body = base64.urlsafe_b64decode(message['payload']['body']['data']).decode()
    
    return {
        'success': True,
        'id': message['id'],
        'threadId': message.get('threadId'),
        'from': headers.get('From', ''),
        'to': headers.get('To', ''),
        'subject': headers.get('Subject', ''),
        'date': headers.get('Date', ''),
        'body': body,
        'snippet': message.get('snippet', '')
    }


def handle_mark_read(args: Dict) -> Dict:
    """Mark emails as read."""
    message_ids = args.get('messageIds', [])
    
    if not message_ids:
        return {'success': False, 'error': 'messageIds required'}
    
    gmail_service = get_gmail_service()
    
    # Remove 'UNREAD' label from each message
    for msg_id in message_ids:
        try:
            gmail_service.users().messages().modify(
                userId='me',
                id=msg_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
        except HttpError as e:
            return {'success': False, 'error': f'Failed to mark {msg_id} as read: {e}'}
    
    return {
        'success': True,
        'marked_count': len(message_ids),
        'status': 'marked_as_read'
    }


def handle_reply(args: Dict) -> Dict:
    """Reply to an email."""
    message_id = args.get('messageId')
    body = args.get('body')
    send = args.get('send', True)
    
    if not all([message_id, body]):
        raise ValueError("messageId and body required")
    
    gmail_service = get_gmail_service()
    
    # Get original message for thread ID and subject
    original = gmail_service.users().messages().get(
        userId='me',
        id=message_id,
        format='metadata',
        metadataHeaders=['From', 'Subject']
    ).execute()
    
    headers = {h['name']: h['value'] for h in original['payload']['headers']}
    original_from = headers.get('From', '')
    original_subject = headers.get('Subject', '')
    
    # Add Re: prefix if not present
    reply_subject = original_subject if original_subject.startswith('Re:') else f'Re: {original_subject}'
    
    profile = gmail_service.users().getProfile().execute()
    sender = profile['emailAddress']
    
    message = _create_message(sender, original_from, reply_subject, body)
    
    if send:
        # Add thread ID to reply in same thread
        message['threadId'] = original.get('threadId')
        result = gmail_service.users().messages().send(userId='me', body=message).execute()
        status = 'sent'
    else:
        result = gmail_service.users().drafts().create(userId='me', body={
            'message': message,
            'threadId': original.get('threadId')
        }).execute()
        status = 'draft_created'
    
    return {
        'success': True,
        'messageId': result.get('id') or result.get('message', {}).get('id'),
        'status': status
    }


def handle_forward(args: Dict) -> Dict:
    """Forward an email."""
    message_id = args.get('messageId')
    to_emails = args.get('to', [])
    body = args.get('body', '')
    
    if not message_id or not to_emails:
        raise ValueError("messageId and to emails required")
    
    gmail_service = get_gmail_service()
    
    # Get original message
    original = gmail_service.users().messages().get(
        userId='me',
        id=message_id,
        format='full'
    ).execute()
    
    headers = {h['name']: h['value'] for h in original['payload']['headers']}
    original_subject = headers.get('Subject', '')
    
    # Get original body
    original_body = ''
    if 'parts' in original['payload']:
        for part in original['payload']['parts']:
            if part['mimeType'] == 'text/plain' and 'data' in part['body']:
                original_body = base64.urlsafe_b64decode(part['body']['data']).decode()
                break
    
    # Create forward message
    forward_subject = f'Fwd: {original_subject}'
    full_body = f"{body}\n\n---------- Forwarded message ----------\n{original_body}"
    
    profile = gmail_service.users().getProfile().execute()
    sender = profile['emailAddress']
    
    to = ', '.join(to_emails) if isinstance(to_emails, list) else to_emails
    message = _create_message(sender, to, forward_subject, full_body)
    
    result = gmail_service.users().messages().send(userId='me', body=message).execute()
    
    return {
        'success': True,
        'messageId': result['id'],
        'status': 'forwarded'
    }


def handle_list_labels(args: Dict) -> Dict:
    """List Gmail labels."""
    gmail_service = get_gmail_service()
    results = gmail_service.users().labels().list(userId='me').execute()
    
    labels = [{'id': l['id'], 'name': l['name']} for l in results.get('labels', [])]
    
    return {
        'success': True,
        'count': len(labels),
        'labels': labels
    }


def handle_add_label(args: Dict) -> Dict:
    """Add label to an email."""
    message_id = args.get('messageId')
    label_name = args.get('labelName')
    
    if not all([message_id, label_name]):
        raise ValueError("messageId and labelName required")
    
    gmail_service = get_gmail_service()
    
    # Find or create label
    labels = gmail_service.users().labels().list(userId='me').execute()
    label_id = None
    for label in labels.get('labels', []):
        if label['name'] == label_name:
            label_id = label['id']
            break
    
    if not label_id:
        # Create new label
        new_label = gmail_service.users().labels().create(
            userId='me',
            body={'name': label_name}
        ).execute()
        label_id = new_label['id']
    
    # Add label to message
    gmail_service.users().messages().modify(
        userId='me',
        id=message_id,
        body={'addLabelIds': [label_id]}
    ).execute()
    
    return {
        'success': True,
        'labelId': label_id,
        'status': 'label_added'
    }


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Email MCP Server')
    parser.add_argument('--port', type=int, default=8809, help='Port to run on')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    
    args = parser.parse_args()
    
    print(f"Email MCP Server starting on http://{args.host}:{args.port}")
    print("Available tools: email_send, email_draft, email_search, email_read, etc.")
    print("Press Ctrl+C to stop")
    
    app.run(host=args.host, port=args.port, debug=False)
