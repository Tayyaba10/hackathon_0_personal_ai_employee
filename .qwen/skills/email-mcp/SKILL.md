---
name: email-mcp
description: |
  Email automation using Gmail MCP. Send, draft, search, and manage emails.
  Use when tasks require sending emails, reading inbox, or managing Gmail.
  Requires Gmail API credentials setup.
---

# Email MCP Skill

Automate email operations via Gmail MCP server.

## Prerequisites

### 1. Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials
5. Download `credentials.json`

### 2. Install Dependencies

```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### 3. Authorize Gmail API

```bash
cd scripts
python authorize.py
```

This creates a `token.json` file with your credentials.

## Server Lifecycle

### Start Server

```bash
# Using helper script
bash scripts/start-server.sh

# Or manually
python scripts/email_mcp_server.py --port 8809
```

### Stop Server

```bash
# Using helper script
bash scripts/stop-server.sh

# Or manually
python scripts/mcp-client.py call -u http://localhost:8809 -t email_close -p '{}'
```

## Quick Reference

### Send Email

```bash
python scripts/mcp-client.py call -u http://localhost:8809 \
  -t email_send -p '{
    "to": "recipient@example.com",
    "subject": "Meeting Reminder",
    "body": "Hi, this is a reminder about our meeting tomorrow.",
    "cc": ["manager@example.com"]
  }'
```

### Draft Email (for approval)

```bash
python scripts/mcp-client.py call -u http://localhost:8809 \
  -t email_draft -p '{
    "to": "client@example.com",
    "subject": "Invoice #123",
    "body": "Please find attached your invoice.",
    "attachments": ["/path/to/invoice.pdf"]
  }'
```

### Search Emails

```bash
python scripts/mcp-client.py call -u http://localhost:8809 \
  -t email_search -p '{
    "query": "is:unread from:important@client.com",
    "maxResults": 10
  }'
```

### Read Email

```bash
python scripts/mcp-client.py call -u http://localhost:8809 \
  -t email_read -p '{
    "messageId": "msg_12345"
  }'
```

### Mark as Read

```bash
python scripts/mcp-client.py call -u http://localhost:8809 \
  -t email_mark_read -p '{
    "messageIds": ["msg_12345", "msg_12346"]
  }'
```

### Reply to Email

```bash
python scripts/mcp-client.py call -u http://localhost:8809 \
  -t email_reply -p '{
    "messageId": "msg_12345",
    "body": "Thank you for your email. I will get back to you soon."
  }'
```

### Forward Email

```bash
python scripts/mcp-client.py call -u http://localhost:8809 \
  -t email_forward -p '{
    "messageId": "msg_12345",
    "to": ["forward@example.com"],
    "body": "FYI"
  }'
```

## Workflow: Send Invoice Email

1. Generate invoice PDF
2. Create approval request in `/Pending_Approval/`
3. Human moves to `/Approved/`
4. MCP sends email with attachment

```bash
# After approval
python scripts/mcp-client.py call -u http://localhost:8809 \
  -t email_send -p '{
    "to": "client@company.com",
    "subject": "Invoice #123 - March 2026",
    "body": "Dear Client,\n\nPlease find attached your invoice for March 2026.\n\nBest regards",
    "attachments": ["AI_Employee_Vault/Invoices/invoice_123.pdf"]
  }'
```

## Workflow: Process Unread Emails

1. Search for unread important emails
2. Create action files in `/Needs_Action/`
3. Qwen Code processes and drafts replies
4. Human approves and sends

## Tool Reference

| Tool | Description | Requires Approval |
|------|-------------|-------------------|
| `email_send` | Send email immediately | Yes (new recipients) |
| `email_draft` | Create draft email | No |
| `email_search` | Search emails | No |
| `email_read` | Read email content | No |
| `email_mark_read` | Mark emails as read | No |
| `email_reply` | Reply to email | Yes |
| `email_forward` | Forward email | Yes |
| `email_list_labels` | List Gmail labels | No |
| `email_add_label` | Add label to email | No |

## Human-in-the-Loop Pattern

For sensitive email actions (sending to new contacts, replies):

1. **Create approval file** in `/Pending_Approval/`:

```markdown
---
type: approval_request
action: email_send
to: newclient@example.com
subject: Project Proposal
status: pending
---

## Email Details
- **To**: newclient@example.com
- **Subject**: Project Proposal
- **Body**: Dear...

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

2. **Human reviews** and moves to `/Approved/`
3. **Orchestrator executes** the email send

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication failed | Re-run `python authorize.py` |
| Token expired | Delete `token.json` and re-authorize |
| API quota exceeded | Wait 24 hours or request quota increase |
| Attachment not found | Use absolute file paths |
| Server not responding | Restart: `bash scripts/stop-server.sh && bash scripts/start-server.sh` |

## Security Notes

- Never commit `credentials.json` or `token.json` to git
- Store credentials in environment variables when possible
- Use app-specific passwords for 2FA accounts
- Review sent emails in Gmail regularly

## Resources

- [Gmail API Documentation](https://developers.google.com/gmail/api)
- [Gmail API Python Quickstart](https://developers.google.com/gmail/api/quickstart/python)
- [OAuth 2.0 Setup](https://developers.google.com/identity/protocols/oauth2)
