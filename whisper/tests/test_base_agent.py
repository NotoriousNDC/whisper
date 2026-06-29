"""Tests for the BaseAgent class"""

import pytest
import asyncio
import json
import tempfile
import shutil
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.base import BaseAgent


class MockAgent(BaseAgent):
    """Mock implementation for testing"""
    
    async def execute(self, goal: str, context: dict) -> dict:
        return {
            "success": True,
            "value": 1.0,
            "output": f"Mock result for: {goal}"
        }


class TestBaseAgent:
    """Test cases for BaseAgent"""
    
    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for testing"""
        temp_path = tempfile.mkdtemp()
        yield temp_path
        shutil.rmtree(temp_path, ignore_errors=True)
    
    @pytest.fixture
    def mock_agent(self, temp_dir):
        """Create a MockAgent with temp memory"""
        agent = MockAgent("test_agent_001")
        # Override memory path to temp directory
        agent.memory_path = Path(temp_dir) / "memory" / "test_agent_001"
        agent.memory_path.mkdir(parents=True, exist_ok=True)
        return agent
    
    def test_agent_initialization(self, mock_agent):
        """Test that agent initializes correctly"""
        assert mock_agent.agent_id == "test_agent_001"
        assert mock_agent.agent_type == "mock"
        assert mock_agent.tasks_completed == 0
        assert mock_agent.total_value_produced == 0.0
    
    def test_state_save_and_load(self, mock_agent):
        """Test state persistence"""
        # Modify state
        mock_agent.tasks_completed = 5
        mock_agent.total_value_produced = 10.5
        
        # Save state
        mock_agent._save_state()
        
        # Create new agent instance to test loading
        new_agent = MockAgent("test_agent_001")
        new_agent.memory_path = mock_agent.memory_path
        new_agent._load_state()
        
        assert new_agent.tasks_completed == 5
        assert new_agent.total_value_produced == 10.5
    
    @pytest.mark.asyncio
    async def test_execute_is_abstract(self):
        """Test that execute is abstract and must be implemented"""
        with pytest.raises(TypeError):
            agent = BaseAgent("test", "base")
    
    def test_log_execution(self, mock_agent):
        """Test execution logging"""
        goal = "test goal"
        result = {"success": True, "value": 2.0}
        
        mock_agent.log_execution(goal, result)
        
        # Check log file exists
        log_file = mock_agent.memory_path / "execution_log.jsonl"
        assert log_file.exists()
        
        # Check log content
        with open(log_file) as f:
            line = f.readline()
            log_entry = json.loads(line)
            assert log_entry["goal"] == goal
            assert log_entry["result"] == result
    
    def test_get_value_estimate_default(self, mock_agent):
        """Test default value estimation"""
        estimate = mock_agent.get_value_estimate("test_task", {})
        assert estimate == 1.0
    
    def test_memory_path_creation(self, mock_agent):
        """Test that memory path is created on init"""
        assert mock_agent.memory_path.exists()
        assert mock_agent.memory_path.is_dir()
