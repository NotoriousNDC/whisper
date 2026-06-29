"""Tests for the ContentAgent"""

import pytest
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.content.agent import ContentAgent


class TestContentAgent:
    """Test cases for ContentAgent"""
    
    @pytest.fixture
    def agent(self, tmp_path):
        """Create ContentAgent with temp memory"""
        agent = ContentAgent("test_content_001")
        agent.memory_path = tmp_path / "memory" / "test_content_001"
        agent.memory_path.mkdir(parents=True, exist_ok=True)
        return agent
    
    @pytest.mark.asyncio
    async def test_write_article(self, agent):
        """Test article writing"""
        context = {
            "task_type": "article",
            "topic": "AI Agents",
            "word_count": 1000
        }
        
        result = await agent.execute("Write article", context)
        
        assert result["success"] is True
        assert result["value"] == 2.0
        assert "output" in result
        assert "AI Agents" in result["output"]["title"]
        assert result["output"]["word_count"] == 1000
    
    @pytest.mark.asyncio
    async def test_write_thread(self, agent):
        """Test thread writing"""
        context = {
            "task_type": "thread",
            "topic": "Python Tips",
            "tweet_count": 5
        }
        
        result = await agent.execute("Write thread", context)
        
        assert result["success"] is True
        assert result["value"] == 1.5
        assert len(result["output"]["tweets"]) == 5
    
    @pytest.mark.asyncio
    async def test_summarize(self, agent):
        """Test content summarization"""
        context = {
            "task_type": "summary",
            "source": "This is a long text that needs to be summarized..." * 10,
            "max_length": 200
        }
        
        result = await agent.execute("Summarize", context)
        
        assert result["success"] is True
        assert result["value"] == 1.0
        assert "summary" in result["output"]
    
    @pytest.mark.asyncio
    async def test_social_post(self, agent):
        """Test social media post creation"""
        context = {
            "task_type": "social",
            "platform": "twitter", 
            "message": "Hello, World!"
        }
        
        result = await agent.execute("Create post", context)
        
        assert result["success"] is True
        assert result["value"] == 0.5
        assert result["output"]["platform"] == "twitter"
    
    @pytest.mark.asyncio
    async def test_unknown_task_type(self, agent):
        """Test handling of unknown task types"""
        context = {
            "task_type": "unknown_task"
        }
        
        result = await agent.execute("Do something", context)
        
        assert result["success"] is True
        # Falls back to generic write
        assert result["value"] == 1.0
    
    @pytest.mark.asyncio
    async def test_no_task_type(self, agent):
        """Test that missing task_type defaults to generic"""
        context = {}
        
        result = await agent.execute("Create content", context)
        
        assert result["success"] is True
        assert "output" in result
