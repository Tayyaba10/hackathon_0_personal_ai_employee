# Odoo Community Setup Guide

## Quick Start

### 1. Start Odoo with Docker Compose

```bash
cd odoo
docker-compose up -d
```

### 2. Wait for Initialization

Odoo takes 2-3 minutes to initialize on first run:

```bash
docker-compose logs -f
```

Wait for: `Odoo is running` message.

### 3. Access Odoo

Open browser: http://localhost:8069

**Default Credentials:**
- Master Password: `master_password_change_me`
- Email: `admin@example.com`
- Password: `admin`

### 4. Create Database

On first access:
1. Enter database name: `odoo`
2. Enter email: `admin@example.com`
3. Enter password: `admin`
4. Select language: English (US)
5. Click "Create Database"

### 5. Install Apps

After login, install these apps for AI Employee integration:

1. **Invoicing** - Create and manage invoices
2. **Accounting** - Full accounting features
3. **CRM** - Customer relationship management
4. **Contacts** - Contact management

## Odoo Configuration for AI Employee

### Step 1: Enable Developer Mode

1. Go to Settings
2. Scroll to bottom
3. Click "Activate the developer mode"

### Step 2: Create API User

1. Go to Settings → Users & Companies → Users
2. Click "Create"
3. Fill in:
   - Name: `AI Employee`
   - Email: `ai.employee@localhost`
   - Password: `ai_employee_secure_password`
4. Set Access Rights:
   - Invoicing / User
   - Accounting / User
   - Contacts / User
5. Save

### Step 3: Generate API Key

1. Click on your user profile (top right)
2. Click "My Profile"
3. Click "Generate API Key"
4. Copy the key (store securely)

### Step 4: Configure Environment Variables

```bash
# Add to your .env file or system environment
export ODOO_URL="http://localhost:8069"
export ODOO_DB="odoo"
export ODOO_USERNAME="ai.employee@localhost"
export ODOO_PASSWORD="ai_employee_secure_password"
export ODOO_API_KEY="your_api_key_here"
```

## Testing Odoo Connection

### Using curl

```bash
# Test JSON-RPC connection
curl -X POST http://localhost:8069/jsonrpc \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
      "service": "common",
      "method": "authenticate",
      "args": ["odoo", "ai.employee@localhost", "ai_employee_secure_password"]
    },
    "id": 1
  }'
```

### Using Python

```bash
cd mcp-servers/odoo-mcp
python test_connection.py
```

## Common Operations

### Create Invoice

```bash
python mcp-client.py call -u http://localhost:8810 \
  -t odoo_create_invoice -p '{
    "partner_name": "Test Client",
    "partner_email": "client@example.com",
    "amount": 1500.00,
    "description": "Consulting Services"
  }'
```

### List Recent Invoices

```bash
python mcp-client.py call -u http://localhost:8810 \
  -t odoo_list_invoices -p '{
    "days": 30
  }'
```

### Sync Transactions

```bash
python mcp-client.py call -u http://localhost:8810 \
  -t odoo_sync_transactions -p '{
    "days": 30
  }'
```

## Troubleshooting

### Odoo Won't Start

```bash
# Check logs
docker-compose logs web
docker-compose logs db

# Restart services
docker-compose down
docker-compose up -d

# Check port is not in use
netstat -ano | findstr :8069
```

### Database Connection Failed

```bash
# Check PostgreSQL is running
docker-compose exec db pg_isready

# Reset database (WARNING: destroys data)
docker-compose down -v
docker-compose up -d
```

### API Authentication Failed

```bash
# Verify credentials
curl -X POST http://localhost:8069/jsonrpc \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
      "service": "common",
      "method": "authenticate",
      "args": ["odoo", "ai.employee@localhost", "YOUR_PASSWORD"]
    },
    "id": 1
  }'

# Should return uid (user ID) if successful
```

## Backup and Restore

### Backup Database

```bash
# Using Odoo backup endpoint
curl -X POST http://localhost:8069/web/database/backup \
  -F "master_password=master_password_change_me" \
  -F "name=odoo" \
  -F "backup_format=zip" \
  -o odoo_backup.zip
```

### Restore Database

```bash
# Stop Odoo
docker-compose down

# Restore via Odoo UI
# 1. Start Odoo: docker-compose up -d
# 2. Go to: http://localhost:8069/web/database/restore
# 3. Upload backup file
# 4. Enter master password
# 5. Click "Restore"
```

## Security Notes

1. **Change default passwords** immediately after setup
2. **Never commit** credentials to git
3. **Use environment variables** for sensitive data
4. **Enable HTTPS** for production use
5. **Regular backups** - schedule weekly backups
6. **Update regularly** - pull latest Odoo image monthly

## Performance Tuning

### For Production

Edit `docker-compose.yml`:

```yaml
services:
  web:
    command: --workers=4 --max-cron-threads=2 --limit-memory-hard=2048
    environment:
      - ODOO_MAX_WORKERS=4
```

### For Development

```yaml
services:
  web:
    command: --dev --workers=0
```

## Resources

- [Odoo Documentation](https://www.odoo.com/documentation)
- [Odoo JSON-RPC API Reference](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)
- [Odoo Docker Hub](https://hub.docker.com/_/odoo)

---
*Odoo Community v19.0 - AI Employee Gold Tier*
