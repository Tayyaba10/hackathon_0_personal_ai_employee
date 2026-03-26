---
name: linkedin-posting
description: |
  LinkedIn automation using Playwright. Create and schedule posts, engage with content,
  and grow your professional network. Use for business promotion and lead generation.
  Requires LinkedIn authentication.
---

# LinkedIn Posting Skill

Automate LinkedIn posting for business promotion and lead generation.

## Prerequisites

1. **Playwright Installed**: Already available from browsing-with-playwright skill
2. **LinkedIn Account**: Must be authenticated
3. **Browser Session**: First run requires manual login

## Quick Start

### Start Browser Session

```bash
# The LinkedIn poster uses the shared browser context
# First run: Login manually when browser opens
python scripts/linkedin_poster.py --login
```

### Post to LinkedIn

```bash
python scripts/mcp-client.py call -u http://localhost:8810 \
  -t linkedin_post -p '{
    "content": "Excited to announce our new AI Employee product! #AI #Automation",
    "schedule": "2026-03-04T09:00:00"
  }'
```

### Check Post Status

```bash
python scripts/mcp-client.py call -u http://localhost:8810 \
  -t linkedin_get_posts -p '{"limit": 5}'
```

## Content Templates

### Business Promotion Post

```
🚀 Exciting News!

We're thrilled to announce [PRODUCT/SERVICE] that helps [TARGET AUDIENCE] 
achieve [BENEFIT] in [TIMEFRAME].

✨ Key Features:
• Feature 1
• Feature 2
• Feature 3

Ready to get started? Visit [LINK]

#YourIndustry #Innovation #Business
```

### Thought Leadership Post

```
💡 Industry Insight:

After working with [NUMBER] clients in [INDUSTRY], I've noticed 
[OBSERVATION/TREND].

Here's what I recommend:

1️⃣ [TIP 1]
2️⃣ [TIP 2]
3️⃣ [TIP 3]

What's your experience? Share in the comments!

#ThoughtLeadership #Industry #Tips
```

### Client Success Story

```
🎉 Client Success Story!

Helped [CLIENT TYPE] achieve [RESULT] in [TIMEFRAME].

The challenge: [PROBLEM]
The solution: [YOUR SOLUTION]
The result: [QUANTIFIABLE OUTCOME]

Want similar results? Let's talk!

#ClientSuccess #Results #Business
```

## Human-in-the-Loop Pattern

For LinkedIn posts, always use approval workflow:

1. **AI creates draft** in `/Pending_Approval/`:

```markdown
---
type: approval_request
action: linkedin_post
content: Excited to announce...
scheduled: 2026-03-04T09:00:00
status: pending
---

## LinkedIn Post Draft

**Content**:
Excited to announce our new AI Employee product! #AI #Automation

**Scheduled For**: March 4, 2026 at 9:00 AM

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

2. **Human reviews** and moves to `/Approved/`
3. **Orchestrator executes** the post

## Best Practices

### Posting Schedule
- **Best times**: Tuesday-Thursday, 9-11 AM
- **Frequency**: 1-2 posts per day maximum
- **Consistency**: Post at same time daily

### Content Guidelines
- Keep posts under 1,300 characters for optimal engagement
- Use 3-5 relevant hashtags
- Include a call-to-action
- Add images when possible (increases engagement 2x)

### Engagement
- Respond to comments within 24 hours
- Engage with others' content daily
- Share relevant industry news

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login required | Run with --login flag, complete authentication |
| Post failed | Check content length, remove invalid characters |
| Rate limited | Wait 24 hours, reduce posting frequency |
| Session expired | Re-run authentication |

## Security Notes

- Never share LinkedIn credentials
- Store session data securely
- Respect LinkedIn's Terms of Service
- Don't automate connection requests (against ToS)

## Resources

- [LinkedIn Marketing Blog](https://business.linkedin.com/marketing-solutions/blog)
- [LinkedIn Content Best Practices](https://business.linkedin.com/content)
