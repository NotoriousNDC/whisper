#!/usr/bin/env python3
"""Whisper - Autonomous AI Agent Organization

Entry point for the Whisper multi-agent system.
Never Stop Producing™
"""

import asyncio
import sys
from pathlib import Path

# Add whisper to path
sys.path.insert(0, str(Path(__file__).parent))

from orchestrator.orchestrator import WhisperOrchestrator, get_orchestrator

# Import agents
from agents.content.agent import ContentAgent
from agents.research.agent import ResearchAgent
from agents.trading.agent import TradingAgent


async def init_agents(orchestrator: WhisperOrchestrator):
    """Initialize and register all agents"""
    
    # Content Agent - creates valuable content
    content_agent = ContentAgent(agent_id="whisper_content_001")
    orchestrator.register_agent(
        agent_id="whisper_content_001",
        agent_type="content",
        agent_instance=content_agent
    )
    
    # Research Agent - monitors and gathers intelligence
    research_agent = ResearchAgent(agent_id="whisper_research_001")
    orchestrator.register_agent(
        agent_id="whisper_research_001",
        agent_type="research",
        agent_instance=research_agent
    )
    
    # Trading Agent - executes trades (safety: confirmations required by default)
    trading_agent = TradingAgent(agent_id="whisper_trading_001")
    orchestrator.register_agent(
        agent_id="whisper_trading_001",
        agent_type="trading",
        agent_instance=trading_agent
    )
    
    print(f"✅ Initialized {len(orchestrator.agents)} agents")


async def bootstrap_tasks(orchestrator: WhisperOrchestrator):
    """Create initial tasks to demonstrate the system"""
    
    print("🚀 Bootstrapping initial tasks...")
    
    # Schedule some example tasks
    orchestrator.create_task(
        agent_type="research",
        goal="Monitor crypto markets for trending topics",
        context={"task_type": "monitor", "keywords": ["bitcoin", "ethereum", "AI agents"]},
        priority=3
    )
    
    orchestrator.create_task(
        agent_type="content",
        goal="Write Twitter thread about AI agents",
        context={"task_type": "thread", "topic": "Autonomous AI Organizations", "tweet_count": 5},
        priority=5
    )
    
    orchestrator.create_task(
        agent_type="trading",
        goal="Analyze current market conditions",
        context={"task_type": "analyze", "market": "polymarket"},
        priority=4
    )
    
    print(f"📋 Queued {len(orchestrator.task_queue)} tasks")


async def run_interactive_mode(orchestrator: WhisperOrchestrator):
    """Run in interactive mode for testing"""
    print("\n💬 Whisper Interactive Mode")
    print("Commands: status | tasks | agents | exit")
    
    while True:
        try:
            command = input("\nwhisper> ").strip().lower()
            
            if command == "exit":
                break
            elif command == "status":
                report = orchestrator.get_status_report()
                print("\n📊 Status Report:")
                print(f"  Agents: {len(report['agents'])}")
                print(f"  Tasks queued: {report['tasks']['queued']}")
                print(f"  Tasks running: {report['tasks']['running']}")
                print(f"  Total value produced: {report['total_value_produced']}")
            elif command == "tasks":
                print(f"\n  Queued: {len(orchestrator.task_queue)}")
                for task in orchestrator.task_queue:
                    print(f"    - [{task.priority}] {task.id}: {task.goal}")
                print(f"\n  Running: {len(orchestrator.running_tasks)}")
                for task_id, task in orchestrator.running_tasks.items():
                    print(f"    - {task_id}: {task.goal}")
            elif command == "agents":
                for agent_id, status in orchestrator.agent_status.items():
                    print(f"\n  {agent_id} ({status.agent_type})")
                    print(f"    Status: {status.status}")
                    print(f"    Tasks completed: {status.total_tasks_completed}")
                    print(f"    Value produced: {status.value_produced}")
            else:
                print("Unknown command. Try: status, tasks, agents, exit")
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\n👋 Goodbye!")


async def main():
    """Main entry point"""
    print("""
╰────────────────────────────────────────0──────────────────────────────────────────╯
│                                                            │
│    🤫 WHISPER ─ Autonomous AI Agent Organization           │
│                                                            │
│    Never Stop Producing™                                  │.n╜
│                                                            │  ╠╜
╰──────────────────────────────────────────────────────────────────────────╯
    """)
    
    # Initialize orchestrator
    orchestrator = get_orchestrator()
    
    # Initialize agents
    await init_agents(orchestrator)
    
    # Create bootstrap tasks
    await bootstrap_tasks(orchestrator)
    
    # Check command line args
    if len(sys.argv) > 1:
        if sys.argv[1] == "--daemon" or sys.argv[1] == "-d":
            # Run in daemon mode
            print("🔄 Running in daemon mode...")
            await orchestrator.run_continuous()
        else:
            print(f"Unknown argument: {sys.argv[1]}")
            print("Usage: python whisper.py [--daemon]")
    else:
        # Run interactive mode
        await run_interactive_mode(orchestrator)
    
    # Cleanup
    orchestrator.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
