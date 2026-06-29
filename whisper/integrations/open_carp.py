"""Open-Carp Integration - Discord Bot Interface

This module integrates Whisper with the open-carp Discord bot,
allowing Noah to control the agent organization via Discord commands.
"""

from typing import Dict, Any
from orchestrator.orchestrator import get_orchestrator


class OpenCarpBridge:
    """
    Bridge between open-carp Discord bot and Whisper agents.
    
    Commands exposed:
    - !whisper status - Get organization status
    - !whisper task <agent_type> <goal> - Create a new task
    - !whisper agents - List all agents
    - !whisper report - Daily value report
    """
    
    def __init__(self):
        self.orchestrator = get_orchestrator()
    
    def handle_command(self, command: str, args: list) -> str:
        """Handle a command from Discord"""
        cmd = command.lower()
        
        if cmd == "status":
            return self._get_status()
        elif cmd == "agents":
            return self._list_agents()
        elif cmd == "task":
            if len(args) < 2:
                return "❌ Usage: !whisper task <agent_type> <goal>"
            return self._create_task(args[0], ' '.join(args[1:]))
        elif cmd == "report":
            return self._get_report()
        elif cmd == "help":
            return self._get_help()
        else:
            return f"❌ Unknown command: {cmd}. Type !whisper help for available commands."
    
    def _get_status(self) -> str:
        """Get current status report"""
        report = self.orchestrator.get_status_report()
        
        status = []
        status.append("## 🤫 Whisper Status")
        status.append("")
        status.append(f"👤 Agents: {len(report['agents'])}")
        status.append(f"📋 Queued: {report['tasks']['queued']}")
        status.append(f"🚀 Running: {report['tasks']['running']}")
        status.append(f"💰 Total Value: {report['total_value_produced']:.2f}")
        
        return "\n".join(status)
    
    def _list_agents(self) -> str:
        """List all registered agents"""
        lines = ["## 🧑‍💻 Registered Agents", ""]
        
        for agent_id, status in self.orchestrator.agent_status.items():
            emoji = "🔄" if status.status == "busy" else "💤"
            lines.append(f"{emoji} **{agent_id}** ({status.agent_type})")
            lines.append(f"   Status: {status.status}")
            lines.append(f"   Tasks: {status.total_tasks_completed}")
            lines.append(f"   Value: {status.value_produced:.2f}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _create_task(self, agent_type: str, goal: str) -> str:
        """Create a new task"""
        try:
            task = self.orchestrator.create_task(
                agent_type=agent_type,
                goal=goal,
                priority=5
            )
            return f"✅ Task created: `{task.id}`\nAgent: {agent_type}\nGoal: {goal}"
        except Exception as e:
            return f"❌ Failed to create task: {str(e)}"
    
    def _get_report(self) -> str:
        """Get daily value report"""
        report = self.orchestrator.get_status_report()
        
        lines = ["## 💵 Daily Value Report", ""]
        lines.append(f"**Total Value Produced:** {report['total_value_produced']:.2f}")
        lines.append(f"**Agents Active:** {len(report['agents'])}")
        lines.append(f"**Tasks Completed (24h):** {report['tasks']['completed_24h']}")
        lines.append("")
        lines.append("### Agent Breakdown")
        
        for agent_id, data in report['agents'].items():
            lines.append(f"- {agent_id}: {data['value_produced']:.2f} value")
        
        return "\n".join(lines)
    
    def _get_help(self) -> str:
        """Get help text"""
        return """## 🤫 Whisper Commands

**!whisper status** - Get organization status
**!whisper agents** - List all agents
**!whisper task <type> <goal>** - Create a task
**!whisper report** - Get value report
**!whisper help** - Show this help

**Agent Types:** content, research, trading, community, code

**Examples:**
```
!whisper task content "Write thread about AI agents"
!whisper task research "Monitor Bitcoin prices"
```
"""


# Singleton instance
_bridge: OpenCarpBridge = None


def get_bridge() -> OpenCarpBridge:
    """Get the bridge singleton"""
    global _bridge
    if _bridge is None:
        _bridge = OpenCarpBridge()
    return _bridge


# Discord bot integration function
def on_discord_message(message_content: str) -> str:
    """
    Called by open-carp when a !whisper command is received.
    
    Args:
        message_content: The full message content
        
    Returns:
        Response to send back to Discord
    """
    parts = message_content.split()
    if len(parts) < 2:
        return "Usage: !whisper <command> [args...]"
    
    command = parts[1]
    args = parts[2:] if len(parts) > 2 else []
    
    bridge = get_bridge()
    return bridge.handle_command(command, args)
