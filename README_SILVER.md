# AI Employee - Silver Tier

**Personal AI Employee Hackathon 0** - Building Autonomous Digital FTEs

A local-first, agent-driven AI employee that proactively manages personal and business affairs using Qwen Code and Obsidian.

## Silver Tier Overview

The Silver Tier extends the Bronze foundation with:

- **Multiple Watchers**: Gmail + WhatsApp + File System monitoring
- **Email MCP**: Send and manage emails via Gmail API
- **LinkedIn Auto-Posting**: Automated business promotion posts
- **Plan.md Creation**: Structured plans for Qwen Code processing
- **HITL Workflow**: Enhanced human-in-the-loop approval system
- **Scheduler**: Cron/Task Scheduler integration for automated tasks

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI EMPLOYEE (Silver Tier)                    │
└─────────────────────────────────────────────────────────────────┘

┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   Gmail     │  │  WhatsApp   │  │   File      │
│   Watcher   │  │   Watcher   │  │   Watcher   │
└──────┬──────┘  └──────┬──────┘  └──────┬──────┘
       │                │                │
       └────────────────┼────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT                             │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │ /Needs_Action/  │ /Plans/  │ /Done/  │ /In_Progress/   │ │
│  │ /Pending_Approval/  │  /Approved/  │  /Rejected/       │ │
│  │ Dashboard.md  │ Company_Handbook.md  │ Business_Goals.md│ │
│  └─────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────────────────────┐
│                    QWEN CODE                                  │
│   (Reads plans, creates approvals, requests HITL)            │
└───────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────────────────────┐
│                    MCP SERVERS                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  Email MCP   │  │  LinkedIn    │  │  Browser (PW)    │   │
│  │  (Gmail)     │  │  Posting     │  │  (WhatsApp)      │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
└───────────────────────────────────────────────────────────────┘
```

## Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.13+ | Watcher scripts |
| Qwen Code | Active | Reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base |
| Node.js | v24+ LTS | MCP servers |
| Playwright | Latest | Browser automation |

## Installation

### 1. Install Python Dependencies

```bash
cd watchers
pip install -r requirements.txt
```

### 2. Setup Email MCP (Gmail)

```bash
# Navigate to email-mcp skill
cd .qwen/skills/email-mcp/scripts

# Install dependencies
pip install -r requirements.txt

# Authorize Gmail API
python authorize.py
```

### 3. Setup LinkedIn Posting

```bash
# Navigate to linkedin-posting skill
cd .qwen/skills/linkedin-posting/scripts

# First-time login (opens browser)
python ../scripts/linkedin_poster.py --login
```

### 4. Set Environment Variables

```bash
# Set vault path
export AI_EMPLOYEE_VAULT="D:\hackathon_0_personal_ai_employee\AI_Employee_Vault"

# Optional: Custom paths
export DROP_FOLDER="D:\path\to\drop"
export GMAIL_CREDENTIALS_DIR="D:\path\to\credentials"
```

## Usage

### Start All Watchers

Open **4 terminal windows**:

```bash
# Terminal 1: File System Watcher
cd watchers
py filesystem_watcher.py

# Terminal 2: Gmail Watcher
cd watchers
py gmail_watcher.py

# Terminal 3: WhatsApp Watcher
cd watchers
py whatsapp_watcher.py

# Terminal 4: Orchestrator
cd watchers
py orchestrator.py
```

### Start Email MCP Server

```bash
cd .qwen/skills/email-mcp/scripts
bash start-server.sh
# Or on Windows:
python email_mcp_server.py --port 8809
```

### Verify Services

```bash
# Check Email MCP
python .qwen/skills/email-mcp/scripts/verify.py

# Check Playwright (for WhatsApp/LinkedIn)
python .qwen/skills/browsing-with-playwright/scripts/verify.py
```

### Process with Qwen Code

```bash
cd AI_Employee_Vault
qwen-code
```

Then prompt:
```
Process all files in Needs_Action folder.
Read Company_Handbook.md for rules.
Create plans and request approvals as needed.
```

## Silver Tier Features

### 1. Gmail Watcher

Monitors Gmail for new unread messages:

```bash
py gmail_watcher.py
```

**Features:**
- Checks every 2 minutes
- Prioritizes keywords: urgent, asap, invoice, payment
- Creates action files in `/Needs_Action/`
- Marks emails as read after processing

### 2. WhatsApp Watcher

Monitors WhatsApp Web for priority messages:

```bash
py whatsapp_watcher.py
```

**Features:**
- Checks every 60 seconds
- Detects keywords in messages
- Requires first-time QR code authentication
- Session persisted for future runs

**First Run:**
1. Start watcher
2. QR code screenshot saved to Logs folder
3. Scan QR with WhatsApp mobile app
4. Session saved for automatic reconnection

### 3. Email MCP Server

Send emails via Gmail API:

```bash
# Start server
cd .qwen/skills/email-mcp/scripts
python email_mcp_server.py --port 8809

# Send email (via MCP client)
python mcp-client.py call -u http://localhost:8809 \
  -t email_send -p '{
    "to": "client@example.com",
    "subject": "Invoice #123",
    "body": "Please find attached your invoice."
  }'
```

### 4. LinkedIn Auto-Posting

Schedule and post to LinkedIn:

```bash
# Post immediately
python .qwen/skills/linkedin-posting/scripts/linkedin_poster.py \
  --content "Excited to announce our new AI Employee! #AI #Automation"

# Schedule for later
python .qwen/skills/linkedin-posting/scripts/linkedin_poster.py \
  --schedule "2026-03-04T09:00:00" \
  --content "Morning motivation post..."
```

### 5. Scheduler Module

Set up automated tasks:

```bash
# Setup default schedules (Daily Briefing 8AM, Weekly Audit Monday 9AM)
py scheduler.py setup-defaults

# List scheduled tasks
py scheduler.py list

# Remove a task
py scheduler.py remove --name daily_briefing
```

### 6. Enhanced HITL Workflow

Silver Tier introduces structured approval requests:

**Approval Flow:**
1. AI detects action requiring approval
2. Creates file in `/Pending_Approval/`
3. Human reviews and moves to `/Approved/`
4. Orchestrator executes the action

**Approval Thresholds:**
| Action | Threshold |
|--------|-----------|
| Payment | ≥ $50 |
| Email (new contact) | Any |
| LinkedIn Post | All posts |
| Bulk Email | ≥ 5 recipients |

## Folder Structure

```
AI_Employee_Vault/
├── Inbox/                  # Drop folder for files
├── Needs_Action/           # Items awaiting processing
├── In_Progress/            # Currently processing (prevents double-work)
├── Plans/                  # Qwen Code's working plans
├── Pending_Approval/       # Awaiting human approval
├── Approved/               # Approved actions ready to execute
├── Rejected/               # Rejected actions
├── Done/                   # Completed items
├── Logs/                   # Activity and audit logs
├── Accounting/             # Financial records
├── Briefings/              # CEO briefings
├── LinkedIn_Posts/         # Posted LinkedIn content
├── Dashboard.md            # Real-time status
├── Company_Handbook.md     # Rules of engagement
└── Business_Goals.md       # Objectives
```

## Testing Silver Tier

### Test Gmail Watcher

1. Send yourself an email with subject "URGENT: Test"
2. Watcher should detect and create action file
3. Check `Needs_Action/EMAIL_*.md`

### Test WhatsApp Watcher

1. Send yourself a WhatsApp message with "invoice"
2. Watcher should detect (if authenticated)
3. Check `Needs_Action/WHATSAPP_*.md`

### Test Email MCP

```bash
# Authorize first
cd .qwen/skills/email-mcp/scripts
python authorize.py

# Send test email
python mcp-client.py call -u http://localhost:8809 \
  -t email_send -p '{
    "to": "your-email@gmail.com",
    "subject": "Silver Tier Test",
    "body": "This is a test from AI Employee Silver Tier!"
  }'
```

### Test LinkedIn Posting

```bash
# Login first
python .qwen/skills/linkedin-posting/scripts/linkedin_poster.py --login

# Post test content
python .qwen/skills/linkedin-posting/scripts/linkedin_poster.py \
  --content "Testing AI Employee Silver Tier! #AI #Automation"
```

### Test Scheduler

```bash
# Setup default schedules
py scheduler.py setup-defaults

# Verify in Windows Task Scheduler or crontab
py scheduler.py list
```

## Troubleshooting

### Gmail Watcher Not Working

```bash
# Check authorization
cd .qwen/skills/email-mcp/scripts
python authorize.py status

# Re-authorize if needed
python authorize.py
```

### WhatsApp Watcher Not Detecting

1. Check session folder exists: `.whatsapp_session`
2. Verify QR code was scanned
3. Check logs: `AI_Employee_Vault/Logs/whatsapp_*.log`

### Email MCP Server Not Starting

```bash
# Check port is free
netstat -ano | findstr :8809

# Kill process if needed
taskkill /PID <PID> /F

# Restart server
python email_mcp_server.py --port 8809
```

### LinkedIn Posting Fails

1. Re-login: `python linkedin_poster.py --login`
2. Check session folder: `.linkedin_session`
3. Verify content length (< 1,300 chars optimal)

## Security Notes

- **Never commit** credentials or tokens to git
- Store sensitive data in environment variables
- Review approval requests before approving
- Audit logs are in `Logs/audit_*.json`

## Next Steps (Gold Tier)

After completing Silver tier, consider adding:
- Odoo accounting integration
- Facebook/Instagram posting
- Twitter (X) integration
- Weekly CEO Briefing generation
- Ralph Wiggum loop for persistence
- Error recovery and graceful degradation

## Project Structure

```
hackathon_0_personal_ai_employee/
├── AI_Employee_Vault/          # Obsidian vault
├── watchers/
│   ├── base_watcher.py         # Base class
│   ├── filesystem_watcher.py   # File monitoring
│   ├── gmail_watcher.py        # Gmail monitoring
│   ├── whatsapp_watcher.py     # WhatsApp monitoring
│   ├── orchestrator.py         # Silver Tier orchestrator
│   ├── scheduler.py            # Task scheduling
│   └── requirements.txt        # Dependencies
├── .qwen/skills/
│   ├── browsing-with-playwright/  # Browser automation
│   ├── email-mcp/                 # Email sending
│   └── linkedin-posting/          # LinkedIn posts
├── README.md                     # This file
└── QWEN.md                       # Project context
```

## Resources

- [Main Hackathon Blueprint](Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Gmail API Documentation](https://developers.google.com/gmail/api)
- [Playwright Documentation](https://playwright.dev/python)
- [Obsidian Documentation](https://help.obsidian.md)
- [Qwen Code Documentation](https://github.com/anthropics/qwen-code)

---
*Silver Tier Implementation - AI Employee v0.2*
