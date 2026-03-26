# Gold Tier Quick Start Guide

Get your AI Employee Gold Tier running in 15 minutes!

## Prerequisites (5 minutes)

### 1. Install Docker Desktop

Download and install: https://www.docker.com/products/docker-desktop

**Verify:**
```bash
docker --version
docker info
```

### 2. Install Python 3.13+

Download: https://www.python.org/downloads/

**Verify:**
```bash
python --version  # Should be 3.13 or higher
```

### 3. Clone/Setup Project

Ensure you're in the project directory:
```bash
cd D:\hackathon_0_personal_ai_employee
```

## Step 1: Run Setup Script (2 minutes)

```bash
python setup_gold_tier.py
```

This will:
- Check Python version
- Verify Docker installation
- Create required directories
- Install dependencies
- Validate Gold Tier files

**Expected output:**
```
✓ Gold Tier setup completed successfully!

Next Steps:
1. Start Odoo: cd odoo && docker-compose up -d
2. Set environment variables
3. Start MCP servers
4. Start watchers and orchestrator
```

## Step 2: Start Odoo (3 minutes first time)

```bash
cd odoo
docker-compose up -d
```

**Wait for initialization** (first time takes 2-3 minutes):
```bash
docker-compose logs -f
# Wait for: "Odoo is running"
```

**Access Odoo UI:**
- Open: http://localhost:8069
- Database: `odoo`
- Email: `admin@example.com`
- Password: `admin`

**Install apps in Odoo:**
1. Click "Invoicing" app
2. Click "Accounting" app
3. Go to Settings → Activate developer mode

## Step 3: Set Environment Variables (2 minutes)

### Windows PowerShell

```powershell
# Basic variables (required)
$env:AI_EMPLOYEE_VAULT="D:\hackathon_0_personal_ai_employee\AI_Employee_Vault"

# Odoo variables
$env:ODOO_URL="http://localhost:8069"
$env:ODOO_DB="odoo"
$env:ODOO_USERNAME="admin"
$env:ODOO_PASSWORD="admin"
$env:ODOO_MCP_URL="http://localhost:8810"

# Facebook variables (optional - skip if not using Facebook)
$env:FACEBOOK_ACCESS_TOKEN="your_token_here"
$env:FACEBOOK_PAGE_ID="your_page_id_here"
$env:FACEBOOK_MCP_URL="http://localhost:8811"
```

### Make Permanent (Optional)

```powershell
# Add to system environment variables
[System.Environment]::SetEnvironmentVariable(
    'AI_EMPLOYEE_VAULT',
    'D:\hackathon_0_personal_ai_employee\AI_Employee_Vault',
    'User'
)
```

## Step 4: Start MCP Servers (3 minutes)

Open **3 separate terminal windows**:

### Terminal 1: Odoo MCP Server

```bash
cd mcp-servers\odoo-mcp
pip install -r requirements.txt
python odoo_mcp_server.py --port 8810
```

**Expected output:**
```
Odoo MCP Server started on http://localhost:8810
Odoo client initialized
```

**Test:**
```bash
curl http://localhost:8810/health
# Should return: {"status": "healthy", "odoo_connected": true}
```

### Terminal 2: Facebook MCP Server (Optional)

```bash
cd mcp-servers\facebook-mcp
pip install -r requirements.txt

# Set your Facebook token first (if using)
$env:FACEBOOK_ACCESS_TOKEN="your_token"
$env:FACEBOOK_PAGE_ID="your_page_id"

python facebook_mcp_server.py --port 8811
```

**Expected output:**
```
Facebook/Instagram MCP Server started on http://localhost:8811
Facebook client initialized
```

**Test:**
```bash
curl http://localhost:8811/health
# Should return: {"status": "healthy", "facebook_connected": true}
```

### Terminal 3: Email MCP Server (if not running)

```bash
cd .qwen\skills\email-mcp\scripts
pip install -r requirements.txt
python email_mcp_server.py --port 8809
```

## Step 5: Start Watchers (2 minutes)

Open **5 separate terminal windows**:

### Terminal 4: File System Watcher

```bash
cd watchers
pip install -r requirements.txt
python filesystem_watcher.py
```

### Terminal 5: Gmail Watcher

```bash
cd watchers
python gmail_watcher.py
```

### Terminal 6: WhatsApp Watcher

```bash
cd watchers
python whatsapp_watcher.py
```

### Terminal 7: Facebook Watcher

```bash
cd watchers
python facebook_watcher.py
```

### Terminal 8: Gold Tier Orchestrator

```bash
cd watchers
python orchestrator_gold.py
```

**Expected output from orchestrator:**
```
Starting Orchestrator (Gold Tier)
Vault: D:\hackathon_0_personal_ai_employee\AI_Employee_Vault
Service status: {'odoo': True, 'facebook': True, 'email': True}
```

## Step 6: Test Gold Tier (5 minutes)

### Test 1: Create Invoice via Odoo MCP

```bash
cd mcp-servers\odoo-mcp
python mcp-client.py call -u http://localhost:8810 \
  -t odoo_create_invoice -p "{
    \"partner_name\": \"Test Client\",
    \"partner_email\": \"test@example.com\",
    \"amount\": 1500.00,
    \"description\": \"Gold Tier Test Invoice\"
  }"
```

**Expected output:**
```json
{
  "success": true,
  "id": 1,
  "number": "INV/2026/0001",
  "amount": 1500.00
}
```

**Verify in Odoo UI:**
1. Open http://localhost:8069
2. Go to: Invoicing → Customers → Invoices
3. See your test invoice

### Test 2: Create Test Action File

```bash
# Create test email action file
$testContent = @"
---
type: email
from: "Test User <test@example.com>"
subject: "Gold Tier Test"
priority: normal
status: pending
---

# Test Email

This is a test for Gold Tier.

## Suggested Actions
- [ ] Reply to sender
- [ ] Mark as done
"@

Set-Content -Path "AI_Employee_Vault\Needs_Action\TEST_EMAIL_001.md" -Value $testContent
```

### Test 3: Watch Processing

1. Check orchestrator logs:
```bash
Get-Content AI_Employee_Vault\Logs\orchestrator_*.log -Tail 20 -Wait
```

2. Watch for:
```
Processing: TEST_EMAIL_001.md
Plan created: PLAN_TEST_EMAIL_*.md
Approval request created: APPROVAL_EMAIL_*.md
```

3. Check Needs_Action folder:
```bash
ls AI_Employee_Vault\Needs_Action\
# File should be moved to In_Progress
```

### Test 4: Generate CEO Briefing

```bash
cd watchers
python ceo_briefing_generator.py
```

**Check output:**
```bash
Get-Content AI_Employee_Vault\Briefings\*_Monday_Briefing.md
```

### Test 5: Check Audit Logs

```bash
Get-Content AI_Employee_Vault\Logs\Audit\audit_*.jsonl
```

## Step 7: Start Qwen Code with Ralph Wiggum Loop

```bash
cd AI_Employee_Vault
qwen-code
```

**Prompt:**
```
Process all files in Needs_Action folder.
Read Company_Handbook.md for rules.
Create plans and request approvals as needed.
Move files to Done when complete.
```

## Verification Checklist

### Infrastructure
- [ ] Docker Desktop running
- [ ] Odoo accessible at http://localhost:8069
- [ ] Odoo MCP server healthy (port 8810)
- [ ] Facebook MCP server healthy (port 8811)
- [ ] Email MCP server healthy (port 8809)

### Watchers
- [ ] File System Watcher running
- [ ] Gmail Watcher running
- [ ] WhatsApp Watcher running
- [ ] Facebook Watcher running
- [ ] Orchestrator running

### Functionality
- [ ] Can create Odoo invoice via MCP
- [ ] Invoice visible in Odoo UI
- [ ] Action files processed by orchestrator
- [ ] Approval requests created
- [ ] CEO Briefing generated
- [ ] Audit logs being written

## Common Issues & Fixes

### Odoo Won't Start

```bash
# Check if port 8069 is in use
netstat -ano | findstr :8069

# Kill the process if needed
taskkill /PID <PID> /F

# Restart Odoo
cd odoo
docker-compose down
docker-compose up -d
```

### MCP Server Connection Failed

```bash
# Check server is running
curl http://localhost:8810/health

# Check firewall
# Windows Defender may block - allow Python

# Restart server
python odoo_mcp_server.py --port 8810
```

### Facebook Token Invalid

1. Get new token: https://developers.facebook.com/tools/explorer
2. Grant permissions: `pages_manage_posts`, `pages_read_engagement`
3. Update environment variable:
```powershell
$env:FACEBOOK_ACCESS_TOKEN="new_token"
```

### Watcher Not Detecting Files

```bash
# Check vault path
echo $env:AI_EMPLOYEE_VAULT

# Check file extension (must be .md)
# Check folder permissions
```

## Next Steps After Setup

### 1. Configure Approval Thresholds

Edit `watchers/orchestrator_gold.py`:
```python
self.approval_thresholds = {
    'payment_auto': 50.0,
    'payment_approval': 500.0,
    'invoice_auto': 500.0,
}
```

### 2. Set Up Facebook/Instagram

Follow: `mcp-servers/facebook-mcp/SETUP_GUIDE.md`

### 3. Customize CEO Briefing

Edit: `watchers/ceo_briefing_generator.py`

### 4. Schedule CEO Briefings

Use Windows Task Scheduler:
```bash
# Run every Monday at 7:00 AM
schtasks /create /tn "AI_Employee_CEO_Briefing" /tr "python watchers/ceo_briefing_generator.py" /sc weekly /d MON /st 07:00
```

### 5. Monitor Health

Create health check script:
```bash
# health_check.ps1
curl http://localhost:8810/health
curl http://localhost:8811/health
Get-Process python | Where-Object {$_.Path -like "*orchestrator*"}
```

## Quick Reference Commands

### Start Everything

```bash
# Terminal 1: Odoo
cd odoo && docker-compose up -d

# Terminal 2: Odoo MCP
cd mcp-servers\odoo-mcp && python odoo_mcp_server.py --port 8810

# Terminal 3: Facebook MCP
cd mcp-servers\facebook-mcp && python facebook_mcp_server.py --port 8811

# Terminal 4-8: Watchers
cd watchers
start powershell -Command "python filesystem_watcher.py"
start powershell -Command "python gmail_watcher.py"
start powershell -Command "python whatsapp_watcher.py"
start powershell -Command "python facebook_watcher.py"
start powershell -Command "python orchestrator_gold.py"
```

### Stop Everything

```bash
# Stop Odoo
cd odoo && docker-compose down

# Kill Python processes
taskkill /F /IM python.exe

# Or use Ctrl+C in each terminal
```

### Check Status

```bash
# Docker status
docker-compose ps

# MCP server health
curl http://localhost:8810/health
curl http://localhost:8811/health

# Recent logs
Get-Content AI_Employee_Vault\Logs\orchestrator_*.log -Tail 20
Get-Content AI_Employee_Vault\Logs\Audit\audit_*.jsonl -Tail 10
```

## Resources

- **Full Documentation**: [README_GOLD.md](README_GOLD.md)
- **Testing Guide**: [GOLD_TIER_TESTING_GUIDE.md](GOLD_TIER_TESTING_GUIDE.md)
- **Summary**: [GOLD_TIER_SUMMARY.md](GOLD_TIER_SUMMARY.md)
- **Odoo Setup**: [odoo/README.md](odoo/README.md)
- **Facebook Setup**: [mcp-servers/facebook-mcp/SETUP_GUIDE.md](mcp-servers/facebook-mcp/SETUP_GUIDE.md)

---
*Gold Tier Quick Start - AI Employee Hackathon 0*
*Estimated setup time: 15-20 minutes*
