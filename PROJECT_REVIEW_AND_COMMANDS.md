# AI Employee - Complete Project Review & Commands

**Silver Tier Implementation** - Personal AI Employee Hackathon 0

---

## 📁 Project Structure

```
D:\hackathon_0_personal_ai_employee\
│
├── 📄 credentials.json                    # Gmail OAuth credentials ✅
├── 📄 setup_silver_tier.py                # One-command complete setup
├── 📄 setup_gmail_auth.py                 # Gmail authorization
├── 📄 setup_linkedin_auth.py              # LinkedIn authorization
├── 📄 verify_silver_tier.py               # Verify installation
│
├── 📚 Documentation
│   ├── README.md                          # Bronze Tier docs
│   ├── README_SILVER.md                   # Silver Tier complete guide
│   ├── SILVER_QUICKSTART.md               # Quick start (5 min setup)
│   ├── SILVER_TIER_SUMMARY.md             # What was built
│   ├── LINKEDIN_WATCHER_GUIDE.md          # LinkedIn Watcher guide
│   ├── LINKEDIN_WATCHER_IMPLEMENTATION.md # LinkedIn technical docs
│   └── QWEN.md                            # Project context
│
├── 📂 watchers/                           # Python watcher scripts
│   ├── base_watcher.py                    # Base class for all watchers
│   ├── filesystem_watcher.py              # Monitors drop folder
│   ├── gmail_watcher.py                   # Monitors Gmail
│   ├── whatsapp_watcher.py                # Monitors WhatsApp Web
│   ├── linkedin_watcher.py                # Monitors LinkedIn (NEW!)
│   ├── orchestrator.py                    # Coordinates everything
│   ├── scheduler.py                       # Cron/Task Scheduler
│   └── requirements.txt                   # Python dependencies
│
├── 📂 .qwen/skills/                       # MCP Servers & Agent Skills
│   ├── browsing-with-playwright/          # Browser automation
│   ├── email-mcp/                         # Gmail API integration
│   │   ├── SKILL.md
│   │   └── scripts/
│   │       ├── email_mcp_server.py
│   │       ├── authorize.py
│   │       ├── mcp-client.py
│   │       └── credentials.json ✅
│   └── linkedin-posting/                  # LinkedIn automation
│       ├── SKILL.md
│       └── scripts/
│           ├── linkedin_poster.py
│           └── mcp-client.py
│
└── 📂 AI_Employee_Vault/                  # Obsidian Vault (Knowledge Base)
    ├── Dashboard.md                       # Real-time status
    ├── Company_Handbook.md                # Rules of engagement
    ├── Business_Goals.md                  # Objectives & metrics
    ├── Inbox/                             # Drop folder for files
    ├── Needs_Action/                      # Items awaiting processing
    ├── Plans/                             # Qwen Code's working plans
    ├── Pending_Approval/                  # Awaiting human approval
    ├── Approved/                          # Approved actions
    ├── Rejected/                          # Rejected actions
    ├── Done/                              # Completed items
    ├── Logs/                              # Activity logs
    ├── Accounting/                        # Financial records
    └── Briefings/                         # CEO briefings
```

---

## 🎯 What This Project Does

Your **AI Employee** is a digital worker that:

### 1. Monitors Communication Channels (Watchers)

| Channel | Watcher | Checks Every | Creates Action Files |
|---------|---------|--------------|---------------------|
| **File System** | `filesystem_watcher.py` | 30 seconds | ✅ Yes |
| **Gmail** | `gmail_watcher.py` | 2 minutes | ✅ Yes |
| **WhatsApp** | `whatsapp_watcher.py` | 1 minute | ✅ Yes |
| **LinkedIn** | `linkedin_watcher.py` | 5 minutes | ✅ Yes |

### 2. Processes with Qwen Code (Brain)

- Reads action files from `/Needs_Action/`
- Creates plans in `/Plans/`
- Requests approval for sensitive actions
- Executes approved actions

### 3. Takes Actions (MCP Servers)

| Action | MCP Server | Status |
|--------|------------|--------|
| Send Emails | Email MCP (Gmail) | ✅ Ready |
| Post to LinkedIn | LinkedIn Poster | ✅ Ready |
| Browse Web | Playwright | ✅ Ready |

### 4. Human-in-the-Loop Approval

For sensitive actions:
1. AI creates approval request in `/Pending_Approval/`
2. You review and move to `/Approved/`
3. AI executes the action

---

## 🚀 Quick Start Commands

### Option 1: Automated Setup (Recommended)

```bash
# Step 1: Complete setup (installs dependencies + authorizes)
cd D:\hackathon_0_personal_ai_employee
python setup_silver_tier.py

# Follow prompts to:
# - Authorize Gmail (opens browser)
# - Authorize LinkedIn (opens browser)
```

### Option 2: Manual Setup

```bash
# 1. Install Python dependencies
cd watchers
pip install -r requirements.txt
playwright install

# 2. Authorize Gmail
cd ..
python setup_gmail_auth.py

# 3. Authorize LinkedIn
python setup_linkedin_auth.py

# 4. Verify installation
python verify_silver_tier.py
```

---

## ▶️ How to Run (Daily Operation)

### Start All Components

You need **6 terminal windows**:

```bash
# ═══════════════════════════════════════════════════════════
# TERMINAL 1: File System Watcher
# ═══════════════════════════════════════════════════════════
cd D:\hackathon_0_personal_ai_employee\watchers
py filesystem_watcher.py
```

```bash
# ═══════════════════════════════════════════════════════════
# TERMINAL 2: Gmail Watcher
# ═══════════════════════════════════════════════════════════
cd D:\hackathon_0_personal_ai_employee\watchers
py gmail_watcher.py
```

```bash
# ═══════════════════════════════════════════════════════════
# TERMINAL 3: WhatsApp Watcher
# ═══════════════════════════════════════════════════════════
cd D:\hackathon_0_personal_ai_employee\watchers
py whatsapp_watcher.py
```

```bash
# ═══════════════════════════════════════════════════════════
# TERMINAL 4: LinkedIn Watcher
# ═══════════════════════════════════════════════════════════
cd D:\hackathon_0_personal_ai_employee\watchers
py linkedin_watcher.py
```

```bash
# ═══════════════════════════════════════════════════════════
# TERMINAL 5: Orchestrator (Coordinator)
# ═══════════════════════════════════════════════════════════
cd D:\hackathon_0_personal_ai_employee\watchers
py orchestrator.py
```

```bash
# ═══════════════════════════════════════════════════════════
# TERMINAL 6: Email MCP Server
# ═══════════════════════════════════════════════════════════
cd D:\hackathon_0_personal_ai_employee\.qwen\skills\email-mcp\scripts
python email_mcp_server.py --port 8809
```

### Then Process with Qwen Code

```bash
# ═══════════════════════════════════════════════════════════
# TERMINAL 7: Qwen Code (The Brain)
# ═══════════════════════════════════════════════════════════
cd D:\hackathon_0_personal_ai_employee\AI_Employee_Vault
qwen-code
```

**Prompt Qwen Code:**
```
Process all files in the Needs_Action folder.
Read Company_Handbook.md for rules and guidelines.
Check Pending_Approval for items awaiting approval.
Create plans for new items and execute approved actions.
Update the Dashboard.md with current status.
```

---

## 📝 Testing Commands

### Test 1: File System Watcher

```bash
# Drop a test file
echo "Please summarize this document" > "AI_Employee_Vault/Inbox/test_doc.txt"

# Wait 30 seconds, then check
dir AI_Employee_Vault\Needs_Action
# Should see: FILE_test_doc.txt.meta.md
```

### Test 2: Gmail Watcher

```bash
# 1. Send yourself an email with subject: "URGENT: Test Invoice"
# 2. Wait 2 minutes
# 3. Check Needs_Action folder
dir AI_Employee_Vault\Needs_Action\EMAIL_*.md
```

### Test 3: Email MCP

```bash
# Send test email
cd .qwen\skills\email-mcp\scripts
python mcp-client.py call -u http://localhost:8809 ^
  -t email_send -p "{\"to\": \"YOUR_EMAIL@gmail.com\", \"subject\": \"Test\", \"body\": \"Silver Tier test!\"}"
```

### Test 4: LinkedIn Watcher

```bash
# 1. Start watcher
cd watchers
py linkedin_watcher.py

# 2. Wait 5 minutes (or send yourself a LinkedIn message)
# 3. Check for action files
dir ..\AI_Employee_Vault\Needs_Action\LINKEDIN_*.md
```

### Test 5: LinkedIn Poster

```bash
# Post to LinkedIn
python .qwen\skills\linkedin-posting\scripts\linkedin_poster.py ^
  --content "Testing AI Employee Silver Tier! #AI #Automation"
```

### Test 6: Verify Installation

```bash
python verify_silver_tier.py
```

---

## 🔧 Troubleshooting Commands

### Problem: Dependencies Missing

```bash
python setup_silver_tier.py
```

### Problem: Gmail Not Authorized

```bash
python setup_gmail_auth.py
```

### Problem: LinkedIn Not Authorized

```bash
python setup_linkedin_auth.py
```

### Problem: Watcher Crashes

```bash
# Check logs
type AI_Employee_Vault\Logs\watcher_*.log
type AI_Employee_Vault\Logs\orchestrator_*.log
```

### Problem: Email MCP Won't Start

```bash
# Check if port 8809 is in use
netstat -ano | findstr :8809

# Kill process if needed
taskkill /PID <PID> /F

# Restart
python .qwen\skills\email-mcp\scripts\email_mcp_server.py --port 8809
```

---

## 📊 Silver Tier Checklist

Review what's been implemented:

### ✅ Bronze Tier (Foundation)
- [x] Obsidian vault with folder structure
- [x] Dashboard.md, Company_Handbook.md, Business_Goals.md
- [x] Filesystem watcher
- [x] Orchestrator with Qwen Code integration

### ✅ Silver Tier (Extensions)
- [x] **Gmail Watcher** - Monitors Gmail for new messages
- [x] **WhatsApp Watcher** - Monitors WhatsApp Web
- [x] **LinkedIn Watcher** - Monitors LinkedIn messages/notifications (NEW!)
- [x] **Email MCP** - Send emails via Gmail API
- [x] **LinkedIn Poster** - Auto-post to LinkedIn
- [x] **Plan.md Creation** - Orchestrator creates structured plans
- [x] **HITL Workflow** - Approval system for sensitive actions
- [x] **Scheduler** - Cron/Task Scheduler integration

### 📋 Requirements Met

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| Two or more Watcher scripts | ✅ | 4 watchers (Gmail, WhatsApp, LinkedIn, File) |
| LinkedIn auto-posting | ✅ | LinkedIn Poster skill |
| Plan.md creation | ✅ | Orchestrator creates plans |
| One working MCP server | ✅ | Email MCP + LinkedIn MCP |
| HITL approval workflow | ✅ | Enhanced approval system |
| Basic scheduling | ✅ | Scheduler module |

---

## 📖 Documentation Reference

| Document | Purpose | When to Read |
|----------|---------|--------------|
| `SILVER_QUICKSTART.md` | 5-minute setup guide | First time setup |
| `README_SILVER.md` | Complete Silver Tier docs | Full reference |
| `SILVER_TIER_SUMMARY.md` | What was built | Overview |
| `LINKEDIN_WATCHER_GUIDE.md` | LinkedIn Watcher usage | Using LinkedIn monitoring |
| `LINKEDIN_WATCHER_IMPLEMENTATION.md` | LinkedIn technical docs | Troubleshooting |
| `QWEN.md` | Project context | AI assistant reference |

---

## 🎯 Typical Workflow

### Morning Startup (9:00 AM)

```bash
# 1. Start all watchers (6 terminals)
# Use commands from "How to Run" section above

# 2. Start Qwen Code
cd AI_Employee_Vault
qwen-code

# 3. Prompt Qwen Code
"Good morning! Process all pending items in Needs_Action.
Review the Dashboard.md and update with current status.
Check if there are any items in Pending_Approval needing my attention."
```

### During the Day

- **Drop files** in `AI_Employee_Vault/Inbox/` for processing
- **Receive emails** → Gmail Watcher creates action files
- **Receive LinkedIn messages** → LinkedIn Watcher creates action files
- **Qwen Code processes** and creates approval requests

### Approval Workflow

1. **Check** `AI_Employee_Vault/Pending_Approval/` folder
2. **Review** approval requests in Obsidian
3. **Approve**: Drag file to `/Approved/` folder
4. **Reject**: Drag file to `/Rejected/` folder
5. **Orchestrator executes** approved actions

### Evening Shutdown

```bash
# Press Ctrl+C in all terminal windows to stop watchers
# Or keep running for 24/7 monitoring
```

---

## 🔐 Security Notes

### Never Commit These Files

```gitignore
# Add to .gitignore
credentials.json
token.json
.linkedin_session/
.whatsapp_session/
*.cache
AI_Employee_Vault/Logs/
```

### Approval Thresholds

| Action | Auto-Approve | Requires Approval |
|--------|--------------|-------------------|
| Email (known contact) | ✅ Under 5 recipients | ❌ 5+ recipients |
| Email (new contact) | ❌ Never | ✅ Always |
| Payment | ✅ Under $50 | ❌ $50+ |
| LinkedIn Post | ❌ Never | ✅ Always |
| File Operations | ✅ Read/Create | ❌ Delete |

---

## 📞 Quick Command Reference

### Setup
```bash
python setup_silver_tier.py           # Complete setup
python setup_gmail_auth.py            # Gmail authorization
python setup_linkedin_auth.py         # LinkedIn authorization
python verify_silver_tier.py          # Verify installation
```

### Start Watchers
```bash
py watchers/filesystem_watcher.py     # File monitoring
py watchers/gmail_watcher.py          # Gmail monitoring
py watchers/whatsapp_watcher.py       # WhatsApp monitoring
py watchers/linkedin_watcher.py       # LinkedIn monitoring
py watchers/orchestrator.py           # Coordinator
```

### Start MCP Servers
```bash
python .qwen/skills/email-mcp/scripts/email_mcp_server.py --port 8809
```

### Process with AI
```bash
cd AI_Employee_Vault
qwen-code                             # Start AI reasoning
```

### Check Status
```bash
dir AI_Employee_Vault\Needs_Action    # Pending items
dir AI_Employee_Vault\Pending_Approval # Awaiting approval
type AI_Employee_Vault\Logs\*.log     # View logs
```

---

## ✅ Ready to Run!

Your AI Employee Silver Tier is **complete and ready**. 

**To start working:**

1. Run: `python setup_silver_tier.py`
2. Follow authorization prompts
3. Start 6 terminals with watcher commands
4. Start Qwen Code
5. Drop a test file in `Inbox/` and watch the magic happen!

---

*Complete Project Review - AI Employee v0.2 (Silver Tier)*
*Last Updated: March 4, 2026*
