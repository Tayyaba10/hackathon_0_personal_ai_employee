# Facebook/Instagram MCP Server Setup Guide

## Prerequisites

1. **Facebook Developer Account**: https://developers.facebook.com
2. **Facebook Page**: You must admin a Facebook Page
3. **Instagram Business Account** (optional): For Instagram integration

## Step 1: Create Facebook App

1. Go to https://developers.facebook.com
2. Click "My Apps" → "Create App"
3. Select "Business" as app type
4. Fill in app details:
   - App Name: `AI Employee Social Media`
   - App Contact Email: your email
5. Click "Create App"

## Step 2: Get Page Access Token

1. Go to https://developers.facebook.com/tools/explorer
2. Select your app from dropdown
3. Click "Get Token" → "Get Page Access Token"
4. Select your Facebook Page
5. Grant these permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `pages_show_list`
   - `read_insights`
6. Copy the generated access token

## Step 3: Get Page ID

1. Go to your Facebook Page
2. Click "About"
3. Find "Facebook Page ID" (number)
4. Copy the Page ID

## Step 4: Get Instagram Business Account ID (Optional)

1. Make sure your Instagram account is:
   - Business or Creator account
   - Connected to your Facebook Page
2. In Graph API Explorer, run:
   ```
   GET /me/accounts?fields=instagram_business_account
   ```
3. Copy the `instagram_business_account.id`

## Step 5: Set Environment Variables

### Windows (PowerShell)

```powershell
$env:FACEBOOK_ACCESS_TOKEN="your_token_here"
$env:FACEBOOK_PAGE_ID="your_page_id_here"
$env:INSTAGRAM_BUSINESS_ACCOUNT_ID="your_instagram_id_here"  # Optional
```

### Windows (Permanent - System Environment Variables)

1. Open System Properties → Advanced → Environment Variables
2. Add new User variables:
   - Name: `FACEBOOK_ACCESS_TOKEN`
   - Value: `your_token_here`
3. Add new User variables:
   - Name: `FACEBOOK_PAGE_ID`
   - Value: `your_page_id_here`
4. (Optional) Add:
   - Name: `INSTAGRAM_BUSINESS_ACCOUNT_ID`
   - Value: `your_instagram_id_here`

### Linux/Mac

```bash
# Add to ~/.bashrc or ~/.zshrc
export FACEBOOK_ACCESS_TOKEN="your_token_here"
export FACEBOOK_PAGE_ID="your_page_id_here"
export INSTAGRAM_BUSINESS_ACCOUNT_ID="your_instagram_id_here"

# Reload
source ~/.bashrc
```

## Step 6: Test Connection

```bash
# Start the server
python facebook_mcp_server.py --port 8811

# In another terminal, test health endpoint
curl http://localhost:8811/health

# Test posting (optional)
python mcp-client.py call -u http://localhost:8811 \
  -t facebook_post -p '{"message": "Test post from AI Employee", "link": "https://example.com"}'
```

## Testing Tools

### Post to Facebook

```bash
python mcp-client.py call -u http://localhost:8811 \
  -t facebook_post -p '{
    "message": "Hello from AI Employee Gold Tier!",
    "link": "https://example.com"
  }'
```

### Get Facebook Insights

```bash
python mcp-client.py call -u http://localhost:8811 \
  -t facebook_get_insights -p '{"days": 7}'
```

### Post to Instagram

```bash
python mcp-client.py call -u http://localhost:8811 \
  -t instagram_post -p '{
    "caption": "Test post from AI Employee! #AI #Automation",
    "image_url": "https://example.com/image.jpg"
  }'
```

Note: Instagram requires a publicly accessible image URL.

### Get Instagram Insights

```bash
python mcp-client.py call -u http://localhost:8811 \
  -t instagram_get_insights -p '{"days": 7}'
```

## Troubleshooting

### "Invalid Access Token"

- Token may have expired (they typically last 1-2 hours)
- Generate a long-lived token: https://developers.facebook.com/docs/facebook-login/guides/access-tokens/long-lived
- Or regenerate in Graph API Explorer

### "Permissions Not Granted"

- Make sure you granted all required permissions
- Some permissions require app review for production use
- For development, use your own Facebook account

### "Instagram Account Not Found"

- Ensure Instagram is a Business/Creator account
- Ensure it's connected to your Facebook Page
- Check INSTAGRAM_BUSINESS_ACCOUNT_ID is correct

### "Image URL Required for Instagram"

- Instagram Graph API requires publicly accessible URLs
- Upload image to a service like Imgur first
- Or use Facebook's Content Publishing API for local files (advanced)

## Token Expiration

| Token Type | Duration | Use Case |
|------------|----------|----------|
| Short-lived | 1-2 hours | Testing |
| Long-lived | 60 days | Production |
| Never expires | Never | System users (advanced) |

### Generate Long-Lived Token

1. Go to https://developers.facebook.com/tools/access_token/
2. Select your short-lived token
3. Click "Extend Access Token"
4. Copy the new long-lived token

## Security Notes

- **Never commit tokens to git**
- Store tokens in environment variables or secrets manager
- Rotate tokens regularly
- Use app roles to limit permissions
- Monitor app activity in Facebook Developer Dashboard

## Resources

- [Facebook Graph API Documentation](https://developers.facebook.com/docs/graph-api)
- [Instagram Graph API Documentation](https://developers.facebook.com/docs/instagram-api)
- [Facebook Access Tokens Guide](https://developers.facebook.com/docs/facebook-login/guides/access-tokens)
- [Graph API Explorer](https://developers.facebook.com/tools/explorer)

---
*Facebook/Instagram MCP Server - AI Employee Gold Tier*
