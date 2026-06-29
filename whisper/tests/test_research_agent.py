"""Tests for the ResearchAgent"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.research.agent import ResearchAgent


class TestResearchAgent:
    """Test cases for ResearchAgent"""
    
    @pytest.fixture
    def agent(self, tmp_path):
        """Create ResearchAgent with temp memory"""
        agent = ResearchAgent("test_research_001")
        agent.memory_path = tmp_path / "memory" / "test_research_001"
        agent.memory_path.mkdir(parents=True, exist_ok=True)
        return agent
    
    @pytest.mark.asyncio
    async def test_monitor_sources(self, agent):
        """Test source monitoring"""
        context = {
            "task_type": "monitor",
            "keywords": ["bitcoin", "ethereum"],
            "sources": ["twitter", "reddit"]
        }
        
        result = await agent.execute("Monitor crypto", context)
        
        assert result["success"] is True
        assert result["value"] == 1.0
        assert result["output"]["findings_count"] == 4  # 2 keywords * 2 sources
    
    @pytest.mark.asyncio
    async def test_deep_research(self, agent):
        """Test deep research capability"""
        context = {
            "task_type": "research",
            "topic": "AI Alignment",
            "depth": "deep"
        }
        
        result = await agent.execute("Research topic", context)
        
        assert result["success"] is True
        assert result["value"] == 3.0  # Deep research has higher value
        assert result["output"]["depth"] == "deep"
    
    @pytest.mark.asyncio
    async def test_compile_report(self, agent):
        """Test report compilation"""
        context = {
            "task_type": "compile",
            "data": {"key": "value", "findings": [1, 2, 3]},
            "format": "markdown"
        }
        
        result = await agent.execute("Compile report", context)
        
        assert result["success"] is True
        assert result["value"] == 2.0
        assert result["output"]["format"] == "markdown"
    
    @pytest.mark.asyncio
    async def test_track_topic(self, agent):
        """Test topic tracking"""
        context = {
            "task_type": "track",
            "topic": "DeFi developments"
        }
        
        result = await agent.execute("Track topic", context)
        
        assert result["success"] is True
        assert result["value"] == 0.5
        assert "DeFi developments" in result["output"]["watchlist"]
    
    @pytest.mark.asyncio 
    async def test_default_sources(self, agent):
        """Test that default sources are used"""
        context = {
            "task_type": "monitor",
            "keywords": ["test"]
        }
        
        result = await agent.execute("Monitor", context)
        
        # Should use default sources
        assert len(result["output"]["sources_checked"]) > 0
