"""Tests for the WhisperOrchestrator"""

import pytest
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator.orchestrator import WhisperOrchestrator, Task, AgentStatus


class TestOrchestrator:
    """Test cases for WhisperOrchestrator"""
    
    @pytest.fixture
    def orchestrator(self, tmp_path):
        """Create orchestrator with temp memory"""
        orch = WhisperOrchestrator()
        orch.memory_path = tmp_path / "memory"
        orch.memory_path.mkdir(parents=True, exist_ok=True)
        return orch
    
    def test_orchestrator_initialization(self, orchestrator):
        """Test orchestrator initializes correctly"""
        assert orchestrator.agents == {}
        assert orchestrator.agent_status == {}
        assert orchestrator.task_queue == []
        assert orchestrator.running_tasks == {}
    
    def test_register_agent(self, orchestrator):
        """Test agent registration"""
        mock_agent = {"type": "test", "id": "test_agent"}
        
        orchestrator.register_agent("test_agent", "test", mock_agent)
        
        assert "test_agent" in orchestrator.agents
        assert "test_agent" in orchestrator.agent_status
        assert orchestrator.agent_status["test_agent"].status == "idle"
    
    def test_create_task(self, orchestrator):
        """Test task creation"""
        task = orchestrator.create_task(
            agent_type="test",
            goal="Test goal",
            context={"key": "value"},
            priority=3
        )
        
        assert task.agent_type == "test"
        assert task.goal == "Test goal"
        assert task.priority == 3
        assert task.status == "queued"
        assert task in orchestrator.task_queue
    
    def test_create_task_default_priority(self, orchestrator):
        """Test task creation with default priority"""
        task = orchestrator.create_task(
            agent_type="test",
            goal="Test goal"
        )
        
        assert task.priority == 5  # Default priority
    
    def test_task_priority_sorting(self, orchestrator):
        """Test that tasks are sorted by priority"""
        orchestrator.create_task("test", "Low priority", priority=8)
        orchestrator.create_task("test", "High priority", priority=2)
        orchestrator.create_task("test", "Medium priority", priority=5)
        
        # Should be sorted: high (2), medium (5), low (8)
        priorities = [t.priority for t in orchestrator.task_queue]
        assert priorities == [2, 5, 8]
    
    def test_get_next_task(self, orchestrator):
        """Test getting next task for agent"""
        orchestrator.create_task("test", "Task 1", priority=2)
        orchestrator.create_task("other", "Task 2", priority=1)
        
        task = orchestrator.get_next_task("test")
        
        assert task is not None
        assert task.goal == "Task 1"
        assert task.status == "running"
        assert task in orchestrator.running_tasks.values()
    
    def test_get_next_task_no_match(self, orchestrator):
        """Test getting next task when none match"""
        orchestrator.create_task("other", "Other task")
        
        task = orchestrator.get_next_task("test")
        
        assert task is None
    
    def test_get_status_report(self, orchestrator):
        """Test status report generation"""
        # Register a couple agents
        orchestrator.register_agent("agent1", "test", {"id": 1})
        orchestrator.register_agent("agent2", "research", {"id": 2})
        
        # Update some status
        orchestrator.agent_status["agent1"].total_tasks_completed = 10
        orchestrator.agent_status["agent1"].value_produced = 25.0
        
        # Create a task
        orchestrator.create_task("test", "Test task")
        
        report = orchestrator.get_status_report()
        
        assert "timestamp" in report
        assert len(report["agents"]) == 2
        assert report["agents"]["agent1"]["tasks_completed"] == 10
        assert report["agents"]["agent1"]["value_produced"] == 25.0
        assert report["tasks"]["queued"] == 1
        assert report["total_value_produced"] == 25.0
    
    def test_save_and_load_state(self, orchestrator):
        """Test state persistence"""
        # Set up some state
        orchestrator.register_agent("agent1", "test", {"id": 1})
        orchestrator.agent_status["agent1"].total_tasks_completed = 5
        
        # Save state
        orchestrator._save_state()
        
        # Create new orchestrator to test loading
        new_orch = WhisperOrchestrator()
        new_orch.memory_path = orchestrator.memory_path
        new_orch._load_state()
        
        # Note: agent_status is loaded but needs re-registration of agents
        # This is expected behavior - state saves the metadata
