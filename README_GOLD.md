# AI Employee - Gold Tier

**Personal AI Employee Hackathon 0** - Building Autonomous Digital FTEs

A comprehensive, local-first, agent-driven AI employee that proactively manages personal and business affairs with full accounting integration, social media automation, and autonomous operations.

## Gold Tier Overview

The Gold Tier represents a **fully autonomous AI employee** with:

- **All Silver Tier features** plus:
- **Odoo Accounting Integration**: Full ERP integration via Docker Compose and JSON-RPC MCP
- **Facebook & Instagram Integration**: Monitor, post, and generate summaries
- **Weekly CEO Briefing**: Autonomous business audit with revenue and bottleneck reports
- **Ralph Wiggum Loop**: Persistent autonomous task completion
- **Error Recovery**: Graceful degradation and retry logic
- **Comprehensive Audit Logging**: Full activity tracking
- **Multi-domain Integration**: Personal + Business unified workflow

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI EMPLOYEE (Gold Tier)                      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   Gmail     │  │  WhatsApp   │  │  Facebook   │  │   File      │
│   Watcher   │  │   Watcher   │  │   Watcher   │  │   Watcher   │
└──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
       │                │                │                │
       └────────────────┼────────────────┼────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT                             │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │ /Needs_Action/  │ /Plans/  │ /Done/  │ /In_Progress/   │ │
│  │ /Pending_Approval/  │  /Approved/  │  /Rejected/       │ │
│  │ Dashboard.md  │ Company_Handbook.md  │ Business_Goals.md│ │
│  │ /Briefings/ (CEO Reports)  │ /Accounting/ (Odoo Sync)  │ │
│  └─────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────────────────────┐
│                    QWEN CODE + Ralph Wiggum Loop              │
│   (Autonomous reasoning with persistence until completion)   │
└───────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────────────────────┐
│                    MCP SERVERS                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  Email MCP   │  │  Facebook/   │  │  Browser (PW)    │   │
│  │  (Gmail)     │  │  Instagram   │  │  (WhatsApp)      │   │
│  └──────────────┘  └──────┬───────┘  └──────────────────┘   │
│                           │                                   │
│                    ┌──────┴───────┐                          │
│                    │  Odoo MCP    │                          │
│                    │  (Accounting)│                          │
│                    └──────┬───────┘                          │
└───────────────────────────┼───────────────────────────────────┘
                            │
                            ▼
┌───────────────────────────────────────────────────────────────┐
│                    ODOO COMMUNITY (Docker)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  Invoicing   │  │  Accounting  │  │  CRM             │   │
│  │  Module      │  │  Module      │  │  Module          │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
└───────────────────────────────────────────────────────────────┘
```

## Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.13+ | Watcher scripts & MCP servers |
| Qwen Code | Active | Reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Node.js | v24+ LTS | MCP servers |
| Docker Desktop | Latest | Odoo Community container |
| Docker Compose | v2.0+ | Odoo orchestration |
| Playwright | Latest | Browser automation |

## Quick Start

### 1. Install Dependencies

```bash
cd watchers
pip install -r requirements.txt
```

### 2. Start Odoo Community (Docker)

```bash
# Start Odoo with PostgreSQL
cd odoo
docker-compose up -d

# Wait for Odoo to initialize (2-3 minutes)
docker-compose logs -f

# Access Odoo at http://localhost:8069
# Default credentials: admin / admin
```

### 3. Setup MCP Servers

```bash
# Start Odoo MCP Server
cd mcp-servers/odoo-mcp
bash start-server.sh  # Or: python odoo_mcp_server.py --port 8810

# Start Facebook MCP Server
cd mcp-servers/facebook-mcp
bash start-server.sh  # Or: python facebook_mcp_server.py --port 8811

# Start Email MCP Server
cd .qwen/skills/email-mcp/scripts
python email_mcp_server.py --port 8809
```

### 4. Configure Environment

```bash
# Set environment variables
export AI_EMPLOYEE_VAULT="D:\hackathon_0_personal_ai_employee\AI_Employee_Vault"
export ODOO_URL="http://localhost:8069"
export ODOO_DB="odoo"
export ODOO_USERNAME="admin"
export ODOO_PASSWORD="admin"
export FACEBOOK_ACCESS_TOKEN="your_token"
export INSTAGRAM_ACCESS_TOKEN="your_token"
```

### 5. Start All Watchers

Open **5 terminal windows**:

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

# Terminal 4: Facebook Watcher
cd watchers
py facebook_watcher.py

# Terminal 5: Orchestrator (Gold Tier)
cd watchers
py orchestrator.py
```

### 6. Start Ralph Wiggum Loop

```bash
# Start autonomous task loop
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

## Gold Tier Features

### 1. Odoo Accounting Integration

Full ERP integration with Odoo Community Edition:

```bash
# Start Odoo
cd odoo
docker-compose up -d

# Configure Odoo MCP
cd mcp-servers/odoo-mcp
python configure.py  # Interactive setup

# Create invoice via MCP
python mcp-client.py call -u http://localhost:8810 \
  -t odoo_create_invoice -p '{
    "partner_name": "Client A",
    "partner_email": "client@example.com",
    "amount": 1500.00,
    "description": "Consulting Services - March 2026"
  }'

# Sync Odoo transactions to vault
python mcp-client.py call -u http://localhost:8810 \
  -t odoo_sync_transactions -p '{
    "days": 30
  }'
```

**Features:**
- Create and send invoices
- Record payments
- Sync bank transactions
- Generate financial reports
- Track accounts receivable/payable

### 2. Facebook Integration

Monitor and post to Facebook:

```bash
# Start Facebook Watcher
cd watchers
py facebook_watcher.py

# Post to Facebook via MCP
python mcp-servers/facebook-mcp/mcp-client.py call -u http://localhost:8811 \
  -t facebook_post -p '{
    "message": "Excited to announce our new AI Employee! #AI #Automation",
    "link": "https://example.com"
  }'

# Get Facebook insights summary
python mcp-servers/facebook-mcp/mcp-client.py call -u http://localhost:8811 \
  -t facebook_get_insights -p '{
    "days": 7
  }'
```

**Features:**
- Monitor Facebook page posts and comments
- Auto-post business updates
- Generate engagement summaries
- Detect mentions and keywords

### 3. Instagram Integration

Post and monitor Instagram:

```bash
# Post to Instagram
python mcp-servers/facebook-mcp/mcp-client.py call -u http://localhost:8811 \
  -t instagram_post -p '{
    "caption": "Behind the scenes at AI Employee HQ! #BehindTheScenes",
    "image_path": "D:\\path\\to\\image.jpg"
  }'

# Get Instagram insights
python mcp-servers/facebook-mcp/mcp-client.py call -u http://localhost:8811 \
  -t instagram_get_insights -p '{
    "days": 7
  }'
```

**Features:**
- Post images with captions
- Monitor comments and DMs
- Generate engagement reports
- Hashtag performance tracking

### 4. Weekly CEO Briefing

Autonomous business audit every Monday:

```bash
# Trigger manual briefing
cd watchers
py ceo_briefing_generator.py

# Briefing saved to:
# AI_Employee_Vault/Briefings/YYYY-MM-DD_Monday_Briefing.md
```

**Includes:**
- Revenue summary (from Odoo)
- Completed tasks analysis
- Bottleneck identification
- Subscription audit
- Proactive suggestions
- Upcoming deadlines

### 5. Ralph Wiggum Loop

Persistent autonomous operation:

```bash
# Start loop with file-based completion
/ralph-loop "Process all pending tasks" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10

# Loop continues until:
# - All files moved to /Done
# - Max iterations reached
# - Manual interrupt
```

### 6. Error Recovery

Graceful degradation and retry logic:

```python
# Automatic retry with exponential backoff
@with_retry(max_attempts=3, base_delay=1, max_delay=60)
def send_email_via_mcp(metadata):
    # Implementation with retry logic
    pass

# Queue-based degradation
# If Gmail API down → Queue emails locally
# If Odoo unavailable → Log transactions locally
# If Qwen Code unavailable → Continue collecting
```

### 7. Audit Logging

Comprehensive activity tracking:

```bash
# View today's logs
cat AI_Employee_Vault/Logs/audit_2026-03-15.json

# Log format:
{
  "timestamp": "2026-03-15T10:30:00Z",
  "action_type": "email_send",
  "actor": "qwen_code",
  "target": "client@example.com",
  "parameters": {"subject": "Invoice #123"},
  "approval_status": "approved",
  "approved_by": "human",
  "result": "success"
}
```

## Folder Structure

```
hackathon_0_personal_ai_employee/
├── AI_Employee_Vault/          # Obsidian vault
│   ├── Inbox/                  # Drop folder
│   ├── Needs_Action/           # Pending items
│   ├── In_Progress/            # Currently processing
│   ├── Plans/                  # Working plans
│   ├── Pending_Approval/       # Awaiting approval
│   ├── Approved/               # Approved actions
│   ├── Rejected/               # Rejected actions
│   ├── Done/                   # Completed items
│   ├── Logs/                   # Audit logs
│   ├── Accounting/             # Financial records
│   ├── Briefings/              # CEO briefings
│   ├── Social_Media/           # Social media posts
│   ├── Invoices/               # Generated invoices
│   ├── Dashboard.md            # Real-time status
│   ├── Company_Handbook.md     # Rules
│   └── Business_Goals.md       # Objectives
├── watchers/                   # Watcher scripts
│   ├── base_watcher.py
│   ├── filesystem_watcher.py
│   ├── gmail_watcher.py
│   ├── whatsapp_watcher.py
│   ├── facebook_watcher.py     # Gold Tier
│   ├── orchestrator.py         # Gold Tier
│   ├── ceo_briefing_generator.py  # Gold Tier
│   ├── retry_handler.py        # Gold Tier
│   ├── audit_logger.py         # Gold Tier
│   └── requirements.txt
├── mcp-servers/                # MCP servers
│   ├── odoo-mcp/               # Gold Tier
│   │   ├── odoo_mcp_server.py
│   │   ├── odoo_client.py
│   │   └── start-server.sh
│   └── facebook-mcp/           # Gold Tier
│       ├── facebook_mcp_server.py
│       ├── facebook_client.py
│       └── start-server.sh
├── odoo/                       # Odoo Docker setup
│   ├── docker-compose.yml
│   └── odoo-custom/            # Custom addons
├── .qwen/skills/               # Qwen skills
│   ├── browsing-with-playwright/
│   ├── email-mcp/
│   └── linkedin-posting/
├── README_GOLD.md              # This file
└── QWEN.md                     # Project context
```

## Testing Gold Tier

### Test Odoo Integration

```bash
# 1. Start Odoo
cd odoo
docker-compose up -d
docker-compose logs -f  # Wait for "Odoo is ready"

# 2. Configure Odoo MCP
cd mcp-servers/odoo-mcp
python configure.py

# 3. Create test invoice
python mcp-client.py call -u http://localhost:8810 \
  -t odoo_create_invoice -p '{
    "partner_name": "Test Client",
    "partner_email": "test@example.com",
    "amount": 100.00,
    "description": "Test Invoice"
  }'

# 4. Verify in Odoo UI
# Open http://localhost:8069
# Navigate to Invoicing → Customers → View invoice
```

### Test Facebook Integration

```bash
# 1. Get Facebook Page Access Token
# Visit: https://developers.facebook.com/tools/explorer
# Generate token with pages_manage_posts, pages_read_engagement

# 2. Set environment variable
export FACEBOOK_ACCESS_TOKEN="your_token"
export FACEBOOK_PAGE_ID="your_page_id"

# 3. Start Facebook MCP
cd mcp-servers/facebook-mcp
python facebook_mcp_server.py --port 8811

# 4. Post test message
python mcp-client.py call -u http://localhost:8811 \
  -t facebook_post -p '{
    "message": "Gold Tier Test Post",
    "link": "https://example.com"
  }'

# 5. Verify on Facebook page
```

### Test CEO Briefing

```bash
# 1. Ensure Odoo has transactions
# Create test invoices in Odoo

# 2. Generate briefing
cd watchers
python ceo_briefing_generator.py

# 3. Review output
cat ../AI_Employee_Vault/Briefings/*_Briefing.md
```

### Test Ralph Wiggum Loop

```bash
# 1. Create test files in Needs_Action
echo "---\ntype: general\n---\n\nTest task" > AI_Employee_Vault/Needs_Action/TEST_1.md
echo "---\ntype: general\n---\n\nTest task 2" > AI_Employee_Vault/Needs_Action/TEST_2.md

# 2. Start Qwen Code with Ralph loop
cd AI_Employee_Vault
qwen-code

# 3. Prompt:
# "Process all files in Needs_Action folder.
#  Read Company_Handbook.md for rules.
#  Create plans and move files to Done when complete."

# 4. Verify files moved to Done
ls AI_Employee_Vault/Done/
```

## Approval Thresholds (Gold Tier)

| Action | Auto-Approve | Require Approval |
|--------|-------------|------------------|
| Payment | < $50 | ≥ $50 |
| Email (known contact) | Yes | New contacts |
| Email (bulk) | < 5 recipients | ≥ 5 recipients |
| Facebook Post | Scheduled posts | Replies, DMs |
| Instagram Post | All posts | None |
| LinkedIn Post | Scheduled posts | Replies, DMs |
| Invoice Creation | < $500 | ≥ $500 |
| Refund Processing | Never | Always |

## Security Notes

### Credential Management

```bash
# NEVER commit these files:
# - .env
# - token.json
# - credentials.json
# - *_session folders

# Use environment variables:
export ODOO_PASSWORD="secure_password"
export FACEBOOK_ACCESS_TOKEN="secure_token"

# Or use secrets manager:
# - macOS Keychain
# - Windows Credential Manager
# - 1Password CLI
```

### Audit Trail

All actions are logged to:
- `AI_Employee_Vault/Logs/audit_YYYY-MM-DD.json`
- `AI_Employee_Vault/Logs/orchestrator_YYYY-MM-DD.log`
- `AI_Employee_Vault/Logs/<watcher>_YYYY-MM-DD.log`

Review logs weekly for anomalies.

## Troubleshooting

### Odoo Not Starting

```bash
# Check Docker containers
docker-compose ps

# View logs
docker-compose logs odoo
docker-compose logs postgres

# Restart
docker-compose down
docker-compose up -d

# Reset (destroys data)
docker-compose down -v
docker-compose up -d
```

### Facebook MCP Authentication Failed

```bash
# Verify token is valid
curl -X GET "https://graph.facebook.com/v18.0/me?access_token=YOUR_TOKEN"

# Token should return page info
# If error, regenerate token at:
# https://developers.facebook.com/tools/explorer

# Check token permissions:
# - pages_manage_posts
# - pages_read_engagement
# - instagram_basic
# - instagram_content_publish
```

### Ralph Wiggum Loop Not Working

```bash
# Verify plugin is loaded
claude --version
# Should show plugins loaded

# Check plugin path
ls ~/.claude/plugins/ralph-wiggum/

# Restart Qwen Code with verbose logging
claude --verbose
```

### CEO Briefing Missing Data

```bash
# 1. Check Odoo connection
python mcp-servers/odoo-mcp/odoo_client.py test-connection

# 2. Verify transactions exist
python mcp-servers/odoo-mcp/odoo_client.py list-invoices --days 30

# 3. Check briefing generator logs
cat AI_Employee_Vault/Logs/ceo_briefing_*.log
```

## Performance Optimization

### Watcher Optimization

```python
# Adjust check intervals based on needs:
# Gmail: 120 seconds (API rate limits)
# WhatsApp: 30 seconds (real-time expected)
# Facebook: 300 seconds (lower priority)
# File System: 10 seconds (local, fast)
```

### Odoo Optimization

```yaml
# In docker-compose.yml:
# - Increase worker processes
# - Configure PostgreSQL shared buffers
# - Mount persistent volume for data
```

### Qwen Code Optimization

```bash
# Use context-efficient prompts
# Break large tasks into sub-tasks
# Leverage Plan.md files for complex workflows
```

## Next Steps (Platinum Tier)

After completing Gold tier, consider adding:

1. **Cloud Deployment**: Run 24/7 on Oracle/AWS VM
2. **Work-Zone Specialization**: Cloud vs Local domain split
3. **Delegation via Synced Vault**: Git/Syncthing sync
4. **A2A Messaging**: Direct agent communication
5. **Multi-Agent Teams**: Specialized agents per domain

## Resources

- [Main Hackathon Blueprint](Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Odoo Documentation](https://www.odoo.com/documentation)
- [Odoo JSON-RPC API](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)
- [Facebook Graph API](https://developers.facebook.com/docs/graph-api)
- [Instagram Graph API](https://developers.facebook.com/docs/instagram-api)
- [Docker Compose Reference](https://docs.docker.com/compose/)

---
*Gold Tier Implementation - AI Employee v0.3*
