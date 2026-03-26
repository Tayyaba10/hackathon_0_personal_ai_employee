# Silver Tier Quick Start Guide

**AI Employee Hackathon 0** - Complete setup and usage guide for Silver Tier.

---

## Quick Setup (5 minutes)

### Step 1: Install Dependencies

```bash
cd D:\hackathon_0_personal_ai_employee
python setup_silver_tier.py
```

This will:
- Install all Python dependencies
- Guide you through Gmail authorization
- Guide you through LinkedIn authorization
- Verify installation

### Step 2: Start Watchers

Open **4 terminal windows** and run:

```bash
# Terminal 1 - File System Watcher
cd D:\hackathon_0_personal_ai_employee\watchers
py filesystem_watcher.py
```

```bash
# Terminal 2 - Gmail Watcher
cd D:\hackathon_0_personal_ai_employee\watchers
py gmail_watcher.py
```

```bash
# Terminal 3 - WhatsApp Watcher
cd D:\hackathon_0_personal_ai_employee\watchers
py whatsapp_watcher.py
```

```bash
# Terminal 4 - Orchestrator
cd D:\hackathon_0_personal_ai_employee\watchers
py orchestrator.py
```

### Step 3: Start Email MCP Server

```bash
# Terminal 5 - Email MCP Server
cd D:\hackathon_0_personal_ai_employee\.qwen\skills\email-mcp\scripts
python email_mcp_server.py --port 8809
```

### Step 4: Process with Qwen Code

```bash
cd D:\hackathon_0_personal_ai_employee\AI_Employee_Vault
qwen-code
```

Then prompt:
```
Process all files in Needs_Action folder.
Read Company_Handbook.md for rules.
Check Pending_Approval for items awaiting approval.
Create plans and execute actions.
```

---

## Manual Setup (if automated setup fails)

### Gmail Setup

1. **Copy credentials** (already done - credentials.json exists)

2. **Authorize Gmail API**:
```bash
python setup_gmail_auth.py
```

3. **Verify authorization**:
```bash
python -c "from pathlib import Path; print('Token exists:', Path('token.json').exists())"
```

### LinkedIn Setup

1. **Login to LinkedIn**:
```bash
python setup_linkedin_auth.py
```

2. **Test posting**:
```bash
python .qwen/skills/linkedin-posting/scripts/linkedin_poster.py --content "Test post from AI Employee Silver Tier! #AI #Automation"
```

---

## Testing Silver Tier

### Test 1: File System Watcher

```bash
# Drop a test file
echo "Please summarize this document" > "AI_Employee_Vault/Inbox/test_doc.txt"

# Check Needs_Action folder
dir AI_Employee_Vault\Needs_Action
```

Expected: `FILE_test_doc.txt.meta.md` created

### Test 2: Gmail Watcher

1. Send yourself an email with subject: "URGENT: Test Invoice"
2. Wait 2 minutes
3. Check `AI_Employee_Vault/Needs_Action/` for new email file

### Test 3: Email MCP

```bash
# Test sending email
cd .qwen/skills/email-mcp/scripts
python mcp-client.py call -u http://localhost:8809 \
  -t email_send -p '{
    "to": "YOUR_EMAIL@gmail.com",
    "subject": "Silver Tier Test",
    "body": "This is a test from AI Employee!"
  }'
```

### Test 4: LinkedIn Posting

```bash
# Post to LinkedIn
python .qwen/skills/linkedin-posting/scripts/linkedin_poster.py \
  --content "Testing AI Employee Silver Tier! Automating social media posting. #AI #Automation"
```

### Test 5: HITL Approval

1. Create approval request file in `AI_Employee_Vault/Pending_Approval/`:

```markdown
---
type: approval_request
action: test_approval
status: pending
---

## Test Approval

Move this file to /Approved to test the workflow.
```

2. Move file to `AI_Employee_Vault/Approved/`
3. Check orchestrator logs for processing

---

## Commands Reference

### Watchers

| Command | Purpose |
|---------|---------|
| `py filesystem_watcher.py` | Monitor drop folder |
| `py gmail_watcher.py` | Monitor Gmail |
| `py whatsapp_watcher.py` | Monitor WhatsApp Web |
| `py orchestrator.py` | Coordinate everything |

### MCP Servers

| Command | Purpose |
|---------|---------|
| `python email_mcp_server.py --port 8809` | Start email server |
| `python mcp-client.py call -t email_send -p '...'` | Send email |

### Setup

| Command | Purpose |
|---------|---------|
| `python setup_silver_tier.py` | Complete setup |
| `python setup_gmail_auth.py` | Gmail authorization |
| `python setup_linkedin_auth.py` | LinkedIn authorization |

---

## Troubleshooting

### Gmail Watcher Not Working

**Problem**: "Token not found"

**Solution**:
```bash
python setup_gmail_auth.py
```

**Problem**: "Credentials invalid"

**Solution**:
1. Delete `token.json`
2. Re-run: `python setup_gmail_auth.py`

### LinkedIn Posting Fails

**Problem**: "Not logged in"

**Solution**:
```bash
python setup_linkedin_auth.py
```

**Problem**: "Post failed"

**Solution**:
- Check content length (< 1,300 chars)
- Remove special characters
- Verify session folder exists: `.linkedin_session`

### Orchestrator Not Processing

**Problem**: "No pending items"

**Solution**:
1. Drop a file in `AI_Employee_Vault/Inbox/`
2. Wait for watcher to process
3. Check `Needs_Action/` folder

**Problem**: "Plan not created"

**Solution**:
- Check orchestrator logs in `AI_Employee_Vault/Logs/orchestrator_*.log`
- Verify file has `.md` extension

### Email MCP Server Won't Start

**Problem**: "Port already in use"

**Solution**:
```bash
# Find process on port 8809
netstat -ano | findstr :8809

# Kill process
taskkill /PID <PID> /F

# Restart server
python email_mcp_server.py --port 8809
```

---

## Silver Tier Checklist

Use this to verify your Silver Tier is complete:

- [ ] **Bronze Tier Complete**
  - [ ] Obsidian vault with folder structure
  - [ ] Dashboard.md, Company_Handbook.md, Business_Goals.md
  - [ ] Filesystem watcher working
  - [ ] Orchestrator running

- [ ] **Multiple Watchers**
  - [ ] Gmail watcher monitoring
  - [ ] WhatsApp watcher monitoring
  - [ ] Filesystem watcher monitoring

- [ ] **MCP Servers**
  - [ ] Email MCP server running
  - [ ] Can send emails via API
  - [ ] Gmail API authorized

- [ ] **LinkedIn Auto-Posting**
  - [ ] LinkedIn session authenticated
  - [ ] Can post to LinkedIn
  - [ ] Approval workflow for posts

- [ ] **HITL Workflow**
  - [ ] Approval requests created in Pending_Approval
  - [ ] Can approve by moving to Approved
  - [ ] Orchestrator processes approved items

- [ ] **Plan.md Creation**
  - [ ] Orchestrator creates plans for items
  - [ ] Plans have checkboxes for tasks
  - [ ] Qwen Code follows plans

- [ ] **Scheduler**
  - [ ] Default schedules created
  - [ ] Daily briefing at 8 AM
  - [ ] Weekly audit on Monday 9 AM

---

## Next Steps (Gold Tier)

After completing Silver tier:

1. **Odoo Accounting Integration**
   - Install Odoo Community
   - Create MCP server for Odoo APIs
   - Integrate invoicing and payments

2. **Social Media Expansion**
   - Facebook/Instagram posting
   - Twitter (X) integration
   - Cross-platform scheduling

3. **Weekly CEO Briefing**
   - Autonomous business audit
   - Revenue and bottleneck reports
   - Proactive suggestions

4. **Ralph Wiggum Loop**
   - Persistent task completion
   - Multi-step autonomous workflows

---

## Resources

- **Main Documentation**: README_SILVER.md
- **Hackathon Blueprint**: Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md
- **Gmail API**: https://developers.google.com/gmail/api
- **Playwright**: https://playwright.dev/python
- **Qwen Code**: https://github.com/anthropics/qwen-code

---

*Silver Tier Quick Start - AI Employee v0.2*
