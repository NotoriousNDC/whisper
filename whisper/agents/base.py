"""Base Agent Class - All Whisper agents inherit from this"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
import json
from pathlib import Path


class BaseAgent(ABC):
    """
    Base class for all Whisper value-producing agents.
    
    Agents are specialized workers that:
    - Execute tasks within their domain
    - Track value they produce
    - Report status to the orchestrator
    - Persist state and learn from execution
    """
    
    def __init__(self, agent_id: str, agent_type: str):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.memory_path = Path(__file__).parent.parent / "memory" / agent_id
        self.memory_path.mkdir(parents=True, exist_ok=True)
        
        # Execution stats
        self.tasks_completed = 0
        self.total_value_produced = 0.0
        self.last_task_time = None
        
        # Load previous state
        self._load_state()
    
    def _load_state(self):
        """Load agent state from disk"""
        state_file = self.memory_path / "state.json"
        if state_file.exists():
            try:
                with open(state_file) as f:
                    state = json.load(f)
                    self.tasks_completed = state.get("tasks_completed", 0)
                    self.total_value_produced = state.get("total_value_produced", 0.0)
            except Exception:
                pass
    
    def _save_state(self):
        """Save agent state to disk"""
        state_file = self.memory_path / "state.json"
        state = {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type,
            "tasks_completed": self.tasks_completed,
            "total_value_produced": self.total_value_produced,
            "last_saved": datetime.now().isoformat()
        }
        try:
            with open(state_file, 'w') as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            print(f"Could not save state: {e}")
    
    @abstractmethod
    async def execute(self, goal: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a task. Must be implemented by subclasses.
        
        Returns a dict with:
        - success: bool
        - value: float (value produced by this task)
        - output: any (task-specific output)
        - error: str (optional, if failed)
        """
        pass
    
    def log_execution(self, goal: str, result: Dict):
        """Log task execution to memory"""
        log_file = self.memory_path / "execution_log.jsonl"
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "goal": goal,
            "result": result
        }
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + "\n")
    
    def get_value_estimate(self, task_type: str, context: Dict) -> float:
        """
        Estimate the value of a potential task.
        Subclasses can override for domain-specific estimation.
        """
        return 1.0  # Default value
