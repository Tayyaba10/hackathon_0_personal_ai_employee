# AI Employee - Bronze Tier

**Personal AI Employee Hackathon 0** - Building Autonomous Digital FTEs

A local-first, agent-driven AI employee that proactively manages personal and business affairs using Qwen Code and Obsidian.

## Overview

This Bronze Tier implementation provides the foundation for your AI Employee:

- **Obsidian Vault**: Local Markdown-based dashboard and memory
- **File System Watcher**: Monitors a drop folder for new files
- **Orchestrator**: Coordinates between watchers and Qwen Code
- **Human-in-the-Loop**: Approval workflow via folder movement

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AI EMPLOYEE (Bronze Tier)                │
└─────────────────────────────────────────────────────────────┘

┌─────────────────┐     ┌──────────────────────────────────────┐
│   Drop Folder   │────▶│         Filesystem Watcher           │
│   (Inbox)       │     │  (Monitors for new files)            │
└─────────────────┘     └──────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT                            │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ /Needs_Action/  │ /Plans/  │ /Done/  │ /Logs/          │ │
│  │ /Pending_Approval/  │  /Approved/  │ /Rejected/        │ │
│  │ Dashboard.md  │ Company_Handbook.md  │ Business_Goals.md│ │
│  └────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────┐
│                    QWEN CODE                                 │
│   (Reads action files, creates plans, requests approval)     │
└──────────────────────────────────────────────────────────────┘
```

## Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.13+ | Watcher scripts |
| Qwen Code | Active | Reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base |
| Git | Latest | Version control |

## Installation

### 1. Clone or Download

```bash
cd hackathon_0_personal_ai_employee
```

### 2. Set Up Python Environment (Optional)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Set Environment Variables

```bash
# Set vault path (optional, defaults to AI_Employee_Vault in project directory)
export AI_EMPLOYEE_VAULT="D:\hackathon_0_personal_ai_employee\AI_Employee_Vault"

# Set drop folder (optional, defaults to vault/Inbox)
export DROP_FOLDER="D:\path\to\your\drop\folder"
```

## Usage

### Start the File System Watcher

The watcher monitors the drop folder for new files:

```bash
cd watchers
python filesystem_watcher.py
```

**What it does:**
- Watches the `Inbox` folder (or custom drop folder)
- When a file is added, creates a `.meta.md` action file in `Needs_Action`
- Copies the file to `Needs_Action` for processing
- Logs all activity

### Start the Orchestrator

The orchestrator coordinates processing:

```bash
cd watchers
python orchestrator.py
```

**What it does:**
- Monitors `Needs_Action` folder for pending items
- Creates plan files for Claude Code to process
- Checks `Approved` folder for actions to execute
- Updates `Dashboard.md` with current status

### Process with Qwen Code

Open Qwen Code in the vault directory:

```bash
cd AI_Employee_Vault
qwen-code
```

Then prompt Qwen Code to:
- Read files in `/Needs_Action`
- Create plans in `/Plans`
- Request approval for sensitive actions
- Move completed items to `/Done`

## Folder Structure

```
AI_Employee_Vault/
├── Inbox/                  # Drop folder for new files
├── Needs_Action/           # Items awaiting processing
├── Plans/                  # Qwen Code's working plans
├── Pending_Approval/       # Awaiting human approval
├── Approved/               # Approved actions ready to execute
├── Rejected/               # Rejected actions
├── Done/                   # Completed items
├── Logs/                   # Activity logs
├── Accounting/             # Financial records
├── Briefings/              # CEO briefings (weekly reports)
├── Dashboard.md            # Real-time status dashboard
├── Company_Handbook.md     # Rules of engagement
└── Business_Goals.md       # Objectives and metrics
```

## Human-in-the-Loop Workflow

### For Sensitive Actions

1. **AI creates approval request** in `/Pending_Approval/`
2. **Human reviews** the request
3. **Human moves file** to `/Approved/` to approve
4. **Human moves file** to `/Rejected/` to reject
5. **Orchestrator processes** approved items

### Example Approval File

```markdown
---
type: approval_request
action: file_processing
status: pending
---

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

## Testing the Bronze Tier

### Quick Test

1. **Start the watcher** (in one terminal):
   ```bash
   cd watchers
   python filesystem_watcher.py
   ```

2. **Drop a file** in the Inbox folder:
   ```bash
   echo "Test content" > "AI_Employee_Vault/Inbox/test_document.txt"
   ```

3. **Check the result**:
   - `AI_Employee_Vault/Needs_Action/` should contain:
     - `FILE_test_document.txt` (copied file)
     - `FILE_test_document.txt.meta.md` (action file)

4. **Start the orchestrator** (in another terminal):
   ```bash
   cd watchers
   python orchestrator.py
   ```

5. **Check the logs**:
   - `AI_Employee_Vault/Logs/` contains activity logs

### Verify Dashboard Updates

Open `AI_Employee_Vault/Dashboard.md` in Obsidian and watch the "Pending Items" count update.

## Configuration

### Company Handbook

Edit `AI_Employee_Vault/Company_Handbook.md` to customize:
- Communication rules
- Financial thresholds
- Priority levels
- Approval workflows

### Business Goals

Edit `AI_Employee_Vault/Business_Goals.md` to set:
- Revenue targets
- Key metrics
- Active projects

## Troubleshooting

### Watcher Not Detecting Files

1. Check the drop folder path is correct
2. Verify file permissions
3. Check logs in `AI_Employee_Vault/Logs/`

### Orchestrator Not Processing

1. Ensure `Needs_Action` folder has `.md` files
2. Check orchestrator logs
3. Verify vault path is correct

### Qwen Code Integration

For Bronze tier, manually invoke Qwen Code:
```bash
cd AI_Employee_Vault
qwen-code
```

Then prompt: "Process all files in Needs_Action folder"

## Next Steps (Silver Tier)

After completing Bronze tier, consider adding:
- Gmail Watcher (email monitoring)
- WhatsApp Watcher (message monitoring)
- MCP Server integration (automated actions)
- Scheduled tasks (cron/Task Scheduler)
- Enhanced approval workflows

## Project Structure

```
hackathon_0_personal_ai_employee/
├── AI_Employee_Vault/      # Obsidian vault (created)
├── watchers/
│   ├── base_watcher.py     # Base class for all watchers
│   ├── filesystem_watcher.py  # File system monitoring
│   ├── orchestrator.py     # Master coordinator
│   └── requirements.txt    # Python dependencies
├── README.md               # This file
└── QWEN.md                 # Project context for AI assistants
```

## Resources

- [Main Hackathon Blueprint](Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Obsidian Documentation](https://help.obsidian.md)
- [Qwen Code Documentation](https://github.com/anthropics/qwen-code)
- [Python Documentation](https://docs.python.org/3/)

## License

This project is part of the Personal AI Employee Hackathon 0.

---
*Bronze Tier Implementation - AI Employee v0.1*
