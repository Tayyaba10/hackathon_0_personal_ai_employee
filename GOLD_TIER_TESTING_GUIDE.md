# Gold Tier Testing Guide

Complete testing guide for AI Employee Gold Tier features.

## Prerequisites Checklist

Before testing, ensure:

- [ ] Docker Desktop installed and running
- [ ] Python 3.13+ installed
- [ ] All dependencies installed: `pip install -r watchers/requirements.txt`
- [ ] Environment variables configured
- [ ] Obsidian vault exists at expected location

## Quick Start Commands

### Windows (PowerShell)

```powershell
# Set environment variables
$env:AI_EMPLOYEE_VAULT="D:\hackathon_0_personal_ai_employee\AI_Employee_Vault"
$env:ODOO_URL="http://localhost:8069"
$env:ODOO_DB="odoo"
$env:ODOO_USERNAME="admin"
$env:ODOO_PASSWORD="admin"
$env:ODOO_MCP_URL="http://localhost:8810"
$env:FACEBOOK_ACCESS_TOKEN="your_token"
$env:FACEBOOK_PAGE_ID="your_page_id"
$env:FACEBOOK_MCP_URL="http://localhost:8811"

# Start Odoo
cd odoo
docker-compose up -d

# Start MCP servers (in separate terminals)
cd ..\mcp-servers\odoo-mcp
python odoo_mcp_server.py --port 8810

cd ..\facebook-mcp
python facebook_mcp_server.py --port 8811

# Start watchers (in separate terminals)
cd ..\watchers
python filesystem_watcher.py
python gmail_watcher.py
python whatsapp_watcher.py
python facebook_watcher.py
python orchestrator_gold.py
```

## Test 1: Odoo Integration

### Step 1: Start Odoo

```bash
cd odoo
docker-compose up -d
docker-compose logs -f
```

Wait for: `Odoo is running` message (2-3 minutes).

### Step 2: Access Odoo UI

Open browser: http://localhost:8069

**First-time setup:**
1. Create database: `odoo`
2. Email: `admin@example.com`
3. Password: `admin`

### Step 3: Start Odoo MCP Server

```bash
cd mcp-servers\odoo-mcp
python odoo_mcp_server.py --port 8810
```

### Step 4: Test Odoo Connection

```bash
cd mcp-servers\odoo-mcp
python test_connection.py
```

**Expected output:**
```
Health check: {'status': 'healthy', 'odoo_connected': True}
Create invoice result: {'success': True, 'id': 1, 'number': 'INV/2026/0001', ...}
```

### Step 5: Create Test Invoice

```bash
python mcp-client.py call -u http://localhost:8810 \
  -t odoo_create_invoice -p '{
    "partner_name": "Test Client",
    "partner_email": "test@example.com",
    "amount": 1500.00,
    "description": "AI Employee Test Invoice"
  }'
```

**Verify in Odoo UI:**
1. Go to http://localhost:8069
2. Navigate to: Invoicing → Customers → Invoices
3. Should see "INV/2026/0001" or similar

### Step 6: List Invoices

```bash
python mcp-client.py call -u http://localhost:8810 \
  -t odoo_list_invoices -p '{"days": 30}'
```

### Success Criteria

- [ ] Odoo starts without errors
- [ ] Can access Odoo UI
- [ ] MCP server connects to Odoo
- [ ] Invoice created successfully
- [ ] Invoice visible in Odoo UI

## Test 2: Facebook Integration

### Step 1: Get Facebook Access Token

1. Visit: https://developers.facebook.com/tools/explorer
2. Select your app
3. Click "Get Token" → "Get Page Access Token"
4. Grant permissions: `pages_manage_posts`, `pages_read_engagement`
5. Copy the token

### Step 2: Set Environment Variables

```powershell
$env:FACEBOOK_ACCESS_TOKEN="your_token_here"
$env:FACEBOOK_PAGE_ID="your_page_id_here"
```

### Step 3: Start Facebook MCP Server

```bash
cd mcp-servers\facebook-mcp
python facebook_mcp_server.py --port 8811
```

### Step 4: Test Health Endpoint

```bash
curl http://localhost:8811/health
```

**Expected output:**
```json
{
  "status": "healthy",
  "facebook_connected": true,
  "instagram_connected": false
}
```

### Step 5: Post to Facebook (Optional)

```bash
python mcp-client.py call -u http://localhost:8811 \
  -t facebook_post -p '{
    "message": "Test post from AI Employee Gold Tier!",
    "link": "https://example.com"
  }'
```

**Verify:** Check your Facebook Page for the post.

### Step 6: Get Facebook Insights

```bash
python mcp-client.py call -u http://localhost:8811 \
  -t facebook_get_insights -p '{"days": 7}'
```

### Success Criteria

- [ ] MCP server starts without errors
- [ ] Health check returns healthy
- [ ] Can post to Facebook (if token valid)
- [ ] Can retrieve insights

## Test 3: Instagram Integration

### Step 1: Get Instagram Business Account ID

```bash
# Using Graph API Explorer
GET /me/accounts?fields=instagram_business_account
```

Copy the `instagram_business_account.id`

### Step 2: Set Environment Variable

```powershell
$env:INSTAGRAM_BUSINESS_ACCOUNT_ID="your_instagram_id_here"
```

### Step 3: Restart Facebook MCP Server

```bash
# Stop existing server (Ctrl+C)
python facebook_mcp_server.py --port 8811
```

### Step 4: Test Instagram Insights

```bash
python mcp-client.py call -u http://localhost:8811 \
  -t instagram_get_insights -p '{"days": 7}'
```

### Success Criteria

- [ ] Instagram client initializes
- [ ] Can retrieve follower count
- [ ] Can retrieve media insights

## Test 4: Facebook Watcher

### Step 1: Start Facebook Watcher

```bash
cd watchers
python facebook_watcher.py
```

### Step 2: Monitor Logs

Check: `AI_Employee_Vault/Logs/facebook_watcher_*.log`

### Step 3: Create Test Facebook Activity

On your Facebook Page:
1. Create a post with keyword "question" or "help"
2. Wait 5 minutes (watcher interval)

### Step 4: Check Needs_Action Folder

```bash
ls AI_Employee_Vault/Needs_Action/
# Should see: FACEBOOK_COMMENT_*.md or FACEBOOK_POST_*.md
```

### Success Criteria

- [ ] Watcher starts without errors
- [ ] Detects new Facebook activity
- [ ] Creates action files in Needs_Action
- [ ] Action files have correct format

## Test 5: CEO Briefing Generator

### Step 1: Ensure Data Exists

Make sure:
- [ ] Odoo has at least one invoice
- [ ] Done folder has completed tasks
- [ ] Business_Goals.md exists

### Step 2: Run Briefing Generator

```bash
cd watchers
python ceo_briefing_generator.py
```

### Step 3: Check Output

```bash
cat AI_Employee_Vault/Briefings/*_Monday_Briefing.md
```

### Expected Content

- Executive summary
- Revenue metrics from Odoo
- Completed tasks list
- Bottleneck analysis
- Social media insights
- Upcoming deadlines
- Proactive suggestions

### Success Criteria

- [ ] Briefing generated without errors
- [ ] Contains financial data from Odoo
- [ ] Lists completed tasks
- [ ] Includes actionable suggestions
- [ ] Proper markdown formatting

## Test 6: Audit Logger

### Step 1: Initialize Audit Logger

```python
from audit_logger import AuditLogger

logger = AuditLogger("D:/hackathon_0_personal_ai_employee/AI_Employee_Vault")
```

### Step 2: Log Test Actions

```python
logger.log_email_sent(
    to="test@example.com",
    subject="Test Email",
    actor="test_script"
)

logger.log_payment_created(
    recipient="Test Client",
    amount=100.00,
    invoice_id="INV/001",
    actor="test_script"
)
```

### Step 3: Verify Logs

```bash
cat AI_Employee_Vault/Logs/Audit/audit_*.jsonl
```

### Success Criteria

- [ ] Logs created in Audit folder
- [ ] JSONL format (one JSON per line)
- [ ] Contains all required fields
- [ ] Timestamps correct

## Test 7: Error Recovery

### Step 1: Test Retry Decorator

```python
from retry_handler import with_retry, TransientError

@with_retry(max_attempts=3, base_delay=1)
def failing_function():
    raise TransientError("Simulated transient error")

try:
    failing_function()
except Exception as e:
    print(f"Expected error after retries: {e}")
```

### Step 2: Test Circuit Breaker

```python
from retry_handler import ErrorRecoveryHandler

handler = ErrorRecoveryHandler("D:/hackathon_0_personal_ai_employee/AI_Employee_Vault")

# Record failures
for i in range(5):
    handler.record_failure("test_service")

# Check circuit breaker
is_available = handler.circuit_breaker_check("test_service")
print(f"Service available: {is_available}")  # Should be False
```

### Success Criteria

- [ ] Retry decorator works
- [ ] Exponential backoff applied
- [ ] Circuit breaker opens after threshold
- [ ] Error reports created

## Test 8: Gold Tier Orchestrator

### Step 1: Start All MCP Servers

Terminal 1:
```bash
cd mcp-servers/odoo-mcp
python odoo_mcp_server.py --port 8810
```

Terminal 2:
```bash
cd mcp-servers/facebook-mcp
python facebook_mcp_server.py --port 8811
```

### Step 2: Start All Watchers

Terminal 3:
```bash
cd watchers
python filesystem_watcher.py
```

Terminal 4:
```bash
cd watchers
python gmail_watcher.py
```

Terminal 5:
```bash
cd watchers
python orchestrator_gold.py
```

### Step 3: Create Test Action File

```bash
cat > AI_Employee_Vault/Needs_Action/TEST_EMAIL_001.md << 'EOF'
---
type: email
from: "Test User <test@example.com>"
subject: "Test Email for Gold Tier"
priority: normal
status: pending
---

# Test Email

This is a test email for Gold Tier testing.

## Suggested Actions
- [ ] Reply to sender
- [ ] Mark as done
EOF
```

### Step 4: Monitor Processing

1. Orchestrator should detect the file
2. Move to In_Progress
3. Create Plan file
4. Create Approval Request
5. Wait for approval

### Step 5: Approve and Execute

```bash
# Move approval file to Approved
mv AI_Employee_Vault/Pending_Approval/APPROVAL_*.md \
   AI_Employee_Vault/Approved/
```

### Step 6: Verify Completion

```bash
ls AI_Employee_Vault/Done/
cat AI_Employee_Vault/Logs/Audit/audit_*.jsonl
```

### Success Criteria

- [ ] Orchestrator detects file
- [ ] Plan created correctly
- [ ] Approval request created
- [ ] After approval, email sent
- [ ] File moved to Done
- [ ] Audit log updated

## Test 9: End-to-End Gold Tier Demo

### Scenario: Client Invoice Request

1. **Trigger**: Email arrives requesting invoice
2. **Detection**: Gmail Watcher creates action file
3. **Processing**: Orchestrator creates plan
4. **Approval**: Human approves invoice creation
5. **Action**: Odoo creates invoice
6. **Follow-up**: Email sent with invoice details
7. **Logging**: All actions logged to audit trail
8. **Reporting**: Included in Monday CEO Briefing

### Step-by-Step

```bash
# 1. Start all services (as shown above)

# 2. Create simulated email action file
cat > AI_Employee_Vault/Needs_Action/EMAIL_INVOICE_REQUEST.md << 'EOF'
---
type: email
from: "Client A <client@example.com>"
subject: "Request for Invoice"
priority: normal
status: pending
---

# Invoice Request

Hi,

Please send me the invoice for the consulting services.

Amount: $2500
Project: Website Redesign

Thanks,
Client A
EOF

# 3. Watch orchestrator logs
tail -f AI_Employee_Vault/Logs/orchestrator_*.log

# 4. Check created files
ls AI_Employee_Vault/Plans/
ls AI_Employee_Vault/Pending_Approval/

# 5. Approve the invoice creation
# (Move file from Pending_Approval to Approved)

# 6. Verify in Odoo
# Check http://localhost:8069 for new invoice

# 7. Check audit logs
cat AI_Employee_Vault/Logs/Audit/audit_*.jsonl
```

## Troubleshooting

### Odoo Won't Start

```bash
# Check Docker
docker-compose ps
docker-compose logs web
docker-compose logs db

# Common issues:
# - Port 8069 in use: netstat -ano | findstr :8069
# - Docker not running: docker info
```

### MCP Server Connection Failed

```bash
# Check server is running
curl http://localhost:8810/health

# Check port
netstat -ano | findstr :8810

# Restart server
python odoo_mcp_server.py --port 8810
```

### Facebook Token Invalid

```bash
# Test token
curl -X GET "https://graph.facebook.com/v18.0/me?access_token=YOUR_TOKEN"

# Should return page info
# If error, regenerate token
```

### Watcher Not Detecting Files

```bash
# Check vault path
echo $env:AI_EMPLOYEE_VAULT

# Check folder permissions
# Check watcher logs
cat AI_Employee_Vault/Logs/watcher_*.log
```

### Audit Logs Not Created

```bash
# Check folder exists
ls AI_Employee_Vault/Logs/Audit/

# Check permissions
# Check audit_logger.py imports
python -c "from audit_logger import AuditLogger; print('OK')"
```

## Performance Benchmarks

| Test | Expected Time | Notes |
|------|--------------|-------|
| Odoo startup | 2-3 min | First time only |
| MCP server start | < 5 sec | Per server |
| Watcher detection | < 5 min | Configurable interval |
| Invoice creation | < 10 sec | Via Odoo API |
| Facebook post | < 5 sec | Via Graph API |
| CEO Briefing | < 30 sec | Depends on data volume |
| Audit log write | < 100 ms | Per operation |

## Gold Tier Completion Checklist

- [ ] Odoo starts and runs in Docker
- [ ] Odoo MCP server operational
- [ ] Can create invoices via MCP
- [ ] Facebook MCP server operational
- [ ] Can post to Facebook via MCP
- [ ] Instagram insights working
- [ ] Facebook Watcher detecting activity
- [ ] CEO Briefing generates correctly
- [ ] Audit Logger recording all actions
- [ ] Error Recovery handling failures
- [ ] Gold Tier Orchestrator coordinating all components
- [ ] End-to-end demo successful

## Next Steps

After completing Gold Tier testing:

1. **Customize**: Adjust approval thresholds, intervals
2. **Document**: Note any configuration specific to your setup
3. **Deploy**: Consider Platinum Tier (cloud deployment)
4. **Monitor**: Set up health monitoring for production

---
*Gold Tier Testing Guide - AI Employee Hackathon 0*
