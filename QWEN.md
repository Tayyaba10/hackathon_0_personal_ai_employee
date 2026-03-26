# Personal AI Employee Hackathon 0

## Project Overview

This repository contains a hackathon project for building **Autonomous Digital FTEs (Full-Time Equivalents)** - AI agents that proactively manage personal and business affairs 24/7. The project uses a **local-first, agent-driven architecture** with Claude Code as the reasoning engine and Obsidian as the knowledge management dashboard.

### Core Concept

A "Digital FTE" is an AI agent built to function like a human employee:
- **Availability**: 168 hours/week (vs human 40 hours)
- **Cost**: $500-$2,000/month (vs human $4,000-$8,000+)
- **Consistency**: 99%+ accuracy with predictable performance

### Architecture Components

| Layer | Component | Purpose |
|-------|-----------|---------|
| **Brain** | Claude Code | Reasoning engine for decision-making |
| **Memory/GUI** | Obsidian (Markdown) | Local dashboard and long-term memory |
| **Senses** | Python Watchers | Monitor Gmail, WhatsApp, filesystems |
| **Hands** | MCP Servers | External actions (email, browser, payments) |
| **Persistence** | Ralph Wiggum Loop | Keeps agent working until task completion |

### Key Features

- **Watcher Architecture**: Lightweight Python scripts monitor inputs and create actionable `.md` files in `/Needs_Action`
- **Human-in-the-Loop**: Sensitive actions require approval via file movement (`/Pending_Approval` → `/Approved`)
- **Monday Morning CEO Briefing**: Autonomous weekly audit generating revenue/bottleneck reports
- **Browser Automation**: Playwright MCP for web interactions (form filling, data extraction)

## Project Structure

```
hackathon_0_personal_ai_employee/
├── Personal AI Employee Hackathon 0_....md   # Main hackathon blueprint (1201 lines)
├── skills-lock.json                          # Qwen skills configuration
├── .gitattributes                            # Git text normalization
├── .qwen/
│   └── skills/
│       └── browsing-with-playwright/         # Browser automation skill
│           ├── SKILL.md                      # Skill documentation
│           ├── references/
│           │   └── playwright-tools.md       # MCP tool reference (22 tools)
│           └── scripts/
│               ├── mcp-client.py             # MCP client for tool calls
│               ├── start-server.sh           # Start Playwright MCP server
│               ├── stop-server.sh            # Stop Playwright MCP server
│               └── verify.py                 # Server health check
```

## Building and Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Primary reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Python | 3.13+ | Watcher scripts & orchestration |
| Node.js | v24+ LTS | MCP servers |
| GitHub Desktop | Latest | Version control |

### Browser Automation (Playwright MCP)

```bash
# Start the Playwright MCP server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Verify server is running
python3 .qwen/skills/browsing-with-playwright/scripts/verify.py

# Stop the server (closes browser first)
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh
```

### MCP Client Usage

```bash
# Navigate to URL
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t browser_navigate -p '{"url": "https://example.com"}'

# Get page snapshot (accessibility tree)
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t browser_snapshot -p '{}'

# Click element (use ref from snapshot)
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t browser_click -p '{"element": "Submit", "ref": "e42"}'

# Take screenshot
python3 scripts/mcp-client.py call -u http://localhost:8808 \
  -t browser_take_screenshot -p '{"type": "png", "fullPage": true}'
```

### Ralph Wiggum Loop (Persistence Pattern)

```bash
# Start autonomous task loop
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

## Development Conventions

### Folder Structure (Obsidian Vault)

```
Vault/
├── Inbox/                    # Raw incoming items
├── Needs_Action/             # Items requiring processing
├── In_Progress/<agent>/      # Claimed tasks (prevents double-work)
├── Pending_Approval/         # Awaiting human approval
├── Approved/                 # Approved actions (triggers execution)
├── Rejected/                 # Rejected actions
├── Done/                     # Completed tasks
├── Plans/                    # Generated plans (Plan.md)
├── Briefings/                # CEO briefings (weekly reports)
├── Accounting/               # Bank transactions, invoices
└── Business_Goals.md         # Objectives and metrics
```

### Watcher Pattern

All watchers follow the `BaseWatcher` pattern:

```python
class BaseWatcher(ABC):
    def check_for_updates(self) -> list:
        '''Return list of new items to process'''
        pass

    def create_action_file(self, item) -> Path:
        '''Create .md file in Needs_Action folder'''
        pass

    def run(self):
        while True:
            items = self.check_for_updates()
            for item in items:
                self.create_action_file(item)
            time.sleep(check_interval)
```

### Human-in-the-Loop Approval

For sensitive actions, Claude creates an approval request:

```markdown
---
type: approval_request
action: payment
amount: 500.00
status: pending
---

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

### Coding Style

- **Python**: Type hints, ABC for base classes, logging for diagnostics
- **Markdown**: YAML frontmatter for metadata, clear section headers
- **Shell scripts**: Helper functions for common operations

## Testing Practices

1. **Verify MCP server** before browser tasks: `verify.py`
2. **Snapshot before interaction**: Always call `browser_snapshot` to get current element refs
3. **Graceful degradation**: Watchers log errors and continue running
4. **Audit logging**: All actions recorded in markdown files

## Available MCP Tools (Playwright)

| Category | Tools |
|----------|-------|
| Navigation | `browser_navigate`, `browser_navigate_back`, `browser_tabs` |
| State | `browser_snapshot`, `browser_take_screenshot` |
| Interaction | `browser_click`, `browser_type`, `browser_fill_form`, `browser_select_option` |
| Advanced | `browser_run_code`, `browser_evaluate`, `browser_wait_for` |
| Utility | `browser_console_messages`, `browser_network_requests`, `browser_close` |

See [`.qwen/skills/browsing-with-playwright/references/playwright-tools.md`](.qwen/skills/browsing-with-playwright/references/playwright-tools.md) for complete tool documentation.

## Hackathon Tiers

| Tier | Time | Deliverables |
|------|------|--------------|
| **Bronze** | 8-12h | Obsidian vault, 1 watcher, Claude integration |
| **Silver** | 20-30h | 2+ watchers, MCP server, HITL workflow, scheduling |
| **Gold** | 40+h | Full integration, Odoo accounting, Ralph Wiggum loop |
| **Platinum** | 60+h | Cloud deployment, Cloud/Local split, A2A messaging |

## Resources

- **Main Blueprint**: [`Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`](Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md) (1201 lines)
- **Research Meetings**: Wednesdays 10:00 PM PKT on Zoom
- **YouTube**: [Panaversity Channel](https://www.youtube.com/@panaversity)
