"""Whisper Orchestrator - Central Command for AI Agent Organization"""

import asyncio
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("whisper.orchestrator")


@dataclass
class Task:
    """Represents a task to be executed by an agent"""
    id: str
    agent_type: str
    priority: int  # 1-10, lower is higher priority
    goal: str
    context: Dict[str, Any]
    status: str = "queued"  # queued, running, completed, failed
    created_at: str = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[Dict] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()


@dataclass
class AgentStatus:
    """Status of a registered agent"""
    agent_id: str
    agent_type: str
    status: str  # idle, busy, offline
    current_task: Optional[str] = None
    last_heartbeat: Optional[str] = None
    total_tasks_completed: int = 0
    value_produced: float = 0.0


class WhisperOrchestrator:
    """
    Central orchestrator for the Whisper autonomous agent organization.
    
    Responsibilities:
    - Task queue management
    - Agent registration and monitoring
    - Task assignment and scheduling
    - Value tracking and reporting
    - Integration coordination
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self.agents: Dict[str, Any] = {}
        self.agent_status: Dict[str, AgentStatus] = {}
        self.task_queue: List[Task] = []
        self.running_tasks: Dict[str, Task] = {}
        self.completed_tasks: List[Task] = []
        self.memory_path = Path(__file__).parent.parent / "memory"
        self.memory_path.mkdir(exist_ok=True)
        
        # Load state if exists
        self._load_state()
        
    def _load_state(self):
        """Load previous state from disk"""
        state_file = self.memory_path / "orchestrator_state.json"
        if state_file.exists():
            try:
                with open(state_file) as f:
                    state = json.load(f)
                    logger.info(f"Loaded state: {len(state.get('completed_tasks', []))} completed tasks")
            except Exception as e:
                logger.warning(f"Could not load state: {e}")
    
    def _save_state(self):
        """Save current state to disk"""
        state_file = self.memory_path / "orchestrator_state.json"
        state = {
            "agent_status": {k: asdict(v) for k, v in self.agent_status.items()},
            "completed_tasks": [asdict(t) for t in self.completed_tasks[-100:]],  # Keep last 100
            "saved_at": datetime.now().isoformat()
        }
        try:
            with open(state_file, 'w') as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            logger.warning(f"Could not save state: {e}")
    
    def register_agent(self, agent_id: str, agent_type: str, agent_instance: Any):
        """Register an agent with the orchestrator"""
        self.agents[agent_id] = agent_instance
        self.agent_status[agent_id] = AgentStatus(
            agent_id=agent_id,
            agent_type=agent_type,
            status="idle"
        )
        logger.info(f"Registered agent: {agent_id} ({agent_type})")
    
    def create_task(self, agent_type: str, goal: str, context: Dict = None, priority: int = 5) -> Task:
        """Create a new task for the queue"""
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.task_queue)}"
        task = Task(
            id=task_id,
            agent_type=agent_type,
            priority=priority,
            goal=goal,
            context=context or {}
        )
        self.task_queue.append(task)
        # Sort by priority
        self.task_queue.sort(key=lambda t: t.priority)
        logger.info(f"Created task {task_id}: {goal} (priority {priority})")
        return task
    
    def get_next_task(self, agent_type: str) -> Optional[Task]:
        """Get the next available task for an agent type"""
        for task in self.task_queue:
            if task.agent_type == agent_type:
                self.task_queue.remove(task)
                self.running_tasks[task.id] = task
                task.status = "running"
                task.started_at = datetime.now().isoformat()
                return task
        return None
    
    async def execute_task(self, agent_id: str, task: Task):
        """Execute a task with the specified agent"""
        agent = self.agents.get(agent_id)
        if not agent:
            task.status = "failed"
            task.result = {"error": f"Agent {agent_id} not found"}
            return
        
        # Update agent status
        self.agent_status[agent_id].status = "busy"
        self.agent_status[agent_id].current_task = task.id
        
        try:
            # Execute the task
            if hasattr(agent, 'execute'):
                result = await agent.execute(task.goal, task.context)
            else:
                result = {"error": "Agent has no execute method"}
            
            # Update task status
            task.status = "completed" if not result.get("error") else "failed"
            task.result = result
            task.completed_at = datetime.now().isoformat()
            
            # Update agent metrics
            self.agent_status[agent_id].total_tasks_completed += 1
            value = result.get("value") if isinstance(result, dict) else 0
            self.agent_status[agent_id].value_produced += float(value or 0)
            
            logger.info(f"Task {task.id} completed by {agent_id}")
            
        except Exception as e:
            task.status = "failed"
            task.result = {"error": str(e)}
            task.completed_at = datetime.now().isoformat()
            logger.error(f"Task {task.id} failed: {e}")
        
        finally:
            # Update agent status
            self.agent_status[agent_id].status = "idle"
            self.agent_status[agent_id].current_task = None
            self.running_tasks.pop(task.id, None)
            self.completed_tasks.append(task)
            self._save_state()
    
    def get_status_report(self) -> Dict:
        """Generate a status report of the organization"""
        return {
            "timestamp": datetime.now().isoformat(),
            "agents": {
                agent_id: {
                    "type": status.agent_type,
                    "status": status.status,
                    "tasks_completed": status.total_tasks_completed,
                    "value_produced": status.value_produced
                }
                for agent_id, status in self.agent_status.items()
            },
            "tasks": {
                "queued": len(self.task_queue),
                "running": len(self.running_tasks),
                "completed_24h": len([t for t in self.completed_tasks 
                    if t.completed_at and datetime.fromisoformat(t.completed_at) > 
                       datetime.now().replace(hour=0, minute=0, second=0)])
            },
            "total_value_produced": sum(s.value_produced for s in self.agent_status.values())
        }
    
    async def run_continuous(self, check_interval: int = 5):
        """Run the orchestrator continuously, checking for tasks"""
        logger.info("Whisper Orchestrator started - Never Stop Producing")
        
        while True:
            # Check for available tasks and idle agents
            for agent_id, status in self.agent_status.items():
                if status.status == "idle":
                    task = self.get_next_task(status.agent_type)
                    if task:
                        asyncio.create_task(self.execute_task(agent_id, task))
            
            await asyncio.sleep(check_interval)
    
    def shutdown(self):
        """Graceful shutdown"""
        logger.info("Orchestrator shutting down...")
        self._save_state()


# Singleton instance
_orchestrator: Optional[WhisperOrchestrator] = None


def get_orchestrator() -> WhisperOrchestrator:
    """Get or create the orchestrator singleton"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = WhisperOrchestrator()
    return _orchestrator
