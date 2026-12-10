# Nexaful Company OS
A local-first, zero-LLM-cost company operations prototype for Nexaful Systems, initially configured for Collapsible Time.

## What works now
- Seven role agents: Founder, CEO, CFO, COO, CMO, CTO and Board.
- SQLite-backed tasks, shared memory and an audit log.
- CEO task routing and deterministic department workflows.
- A local web dashboard to create tasks, run the agent workflow and inspect outputs.
- Human approval boundary: agents prepare recommendations and drafts; they do not publish, spend money, deploy code or make irreversible decisions.

## Requirements
Python 3.10+; no third-party packages and no API keys.

## Run on Windows
From this directory:
```powershell
py -m company_os.app
```
Open http://127.0.0.1:8765

If the command is not recognized, try `python -m company_os.app`.

## Run tests
```powershell
py -m unittest discover -s tests -v
```

## CLI
```powershell
py -m company_os.app --help
```

## Architecture
- `config/agents.json`: roles, responsibilities and permission boundaries.
- `company_os/store.py`: SQLite persistence.
- `company_os/agents.py`: deterministic role-specific work.
- `company_os/orchestrator.py`: routes tasks and records decisions.
- `company_os/app.py`: local HTTP API and dashboard server.
- `dashboard/index.html`: browser interface.
- `data/company_os.sqlite3`: created locally on first run; ignored by Git.

## Important limitation
These are rule-based agents, not language models. They can perform structured work, calculations, routing and drafting from supplied task descriptions. They do not independently browse the internet, understand arbitrary documents, or possess general LLM reasoning. Future model adapters can be added behind the same agent interface. Keep API keys out of this repository.

## Safety and governance
The Board agent reviews strategic risk and approval requirements. Human approval is required before external publication, financial commitments, production changes, or other consequential actions. Do not put private personal data, passwords, API keys or confidential user information into tasks.
