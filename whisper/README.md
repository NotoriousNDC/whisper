# 🤫 Whisper

**Autonomous Organization of AI Agents** - A multi-agent system that produces value 24/7.

## Mission

Build a self-operating organization of specialized AI agents that:
- Works continuously without human intervention
- Specializes in different value-producing domains
- Communicates and coordinates autonomously
- Integrates with `open-carp` ecosystem
- Generates measurable output and value

## Architecture

```
┌─────────────────────────────────────────────┐
│           WHISPER ORCHESTRATOR              │
│         (Central Command & Scheduling)      │
└─────────────────────────────────────────────┘
                      │
    ┌─────────┬──────┴──────┬─────────┐
    ▼         ▼             ▼         ▼
┌───────┐ ┌───────┐   ┌───────┐ ┌───────┐
│ Value │ │ Value │   │ Value │ │ Value │
│ Agent │ │ Agent │   │ Agent │ │ Agent │
│   #1  │ │   #2  │   │   #3  │ │  #N   │
└───┬───┘ └───┬───┘   └───┬───┘ └───┬───┘
    │         │           │         │
    └─────────┴───────────┴─────────┘
                      │
            ┌────────┴────────┐
            ▼               ▼
    ┌──────────────┐ ┌──────────────┐
    │   OUTPUT     │ │   MEMORY     │
    │   QUEUE      │ │   STORE      │
    └──────────────┘ └──────────────┘
```

## Components

### Core Systems

| Component | Purpose | Status |
|-----------|---------|--------|
| `orchestrator/` | Central command & task distribution | 🚧 In Progress |
| `agents/` | Specialized agent implementations | 🚧 In Progress |
| `value/` | Value-producing modules | 🚧 In Progress |
| `memory/` | Persistence & state management | 🚧 In Progress |
| `integrations/` | External service connectors | 🚧 In Progress |
| `dashboard/` | Monitoring & control interface | 📋 Planned |

## Quick Start

```bash
# Setup
pip install -r requirements.txt

# Configure
cp config/.env.example config/.env
# Edit config/.env with your keys

# Run
python whisper.py
```

## Value Agents

Specialized agents designed to produce tangible value:

1. **Content Agent** - Generates articles, threads, summaries
2. **Research Agent** - Monitors sources, compiles intelligence
3. **Trading Agent** - Executes trades based on signals
4. **Community Agent** - Engages on social platforms
5. **Code Agent** - Writes, reviews, and deploys code

## Integration with open-carp

`open-carp` (the Discord bot) acts as the command interface:
- Receives human instructions
- Delegates tasks to whisper agents
- Reports back with results
- Provides status updates

## Never Stop Producing

Whisper runs continuously via:
- Cron jobs for scheduled tasks
- Webhook triggers for events
- Always-on workers for background processing
