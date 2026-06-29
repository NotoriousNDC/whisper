"""Tests for the TradingAgent"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.trading.agent import TradingAgent


class TestTradingAgent:
    """Test cases for TradingAgent"""
    
    @pytest.fixture
    def agent(self, tmp_path):
        """Create TradingAgent with temp memory"""
        agent = TradingAgent("test_trading_001")
        agent.memory_path = tmp_path / "memory" / "test_trading_001"
        agent.memory_path.mkdir(parents=True, exist_ok=True)
        return agent
    
    @pytest.mark.asyncio
    async def test_analyze_market(self, agent):
        """Test market analysis"""
        context = {
            "task_type": "analyze",
            "market": "polymarket",
            "asset": "BTC-USD"
        }
        
        result = await agent.execute("Analyze market", context)
        
        assert result["success"] is True
        assert result["value"] == 1.5
        assert result["output"]["market"] == "polymarket"
        assert result["output"]["asset"] == "BTC-USD"
    
    @pytest.mark.asyncio
    async def test_process_signal_pending_confirmation(self, agent):
        """Test signal processing requires confirmation by default"""
        context = {
            "task_type": "signal",
            "signal": {
                "strategy": "momentum",
                "action": "BUY",
                "market": "kalshi",
                "size": 100
            }
        }
        
        result = await agent.execute("Process signal", context)
        
        assert result["success"] is True
        assert result["output"]["status"] == "PENDING_CONFIRMATION"
    
    @pytest.mark.asyncio
    async def test_process_signal_incomplete(self, agent):
        """Test incomplete signal handling"""
        context = {
            "task_type": "signal",
            "signal": {
                "strategy": "momentum"
                # Missing action and market
            }
        }
        
        result = await agent.execute("Process signal", context)
        
        assert result["success"] is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_execute_trade(self, agent):
        """Test trade execution"""
        context = {
            "task_type": "execute",
            "market": "polymarket",
            "action": "BUY",
            "size": 500
        }
        
        result = await agent.execute("Execute trade", context)
        
        assert result["success"] is True
        assert result["value"] == 2.0
        assert "trade_id" in result["output"]
        assert result["output"]["status"] == "EXECUTED"
        
        # Check order was added to pending
        assert len(agent.pending_orders) == 1
    
    @pytest.mark.asyncio
    async def test_execute_trade_exceeds_limit(self, agent):
        """Test that oversized trades are rejected"""
        context = {
            "task_type": "execute",
            "market": "polymarket",
            "action": "BUY",
            "size": 999999  # Exceeds max_position_size
        }
        
        result = await agent.execute("Execute trade", context)
        
        assert result["success"] is False
        assert "error" in result
        assert "exceeds limit" in result["error"]
    
    @pytest.mark.asyncio
    async def test_monitor_positions(self, agent):
        """Test position monitoring"""
        # Add a test position
        agent.positions["test_position"] = {"asset": "BTC", "size": 100}
        agent.pnl_total = 50.0
        
        context = {
            "task_type": "monitor"
        }
        
        result = await agent.execute("Monitor positions", context)
        
        assert result["success"] is True
        assert result["output"]["positions_count"] == 1
        assert result["output"]["pnl_total"] == 50.0
    
    @pytest.mark.asyncio
    async def test_close_position(self, agent):
        """Test position closing"""
        # Add a test position
        agent.positions["pos_001"] = {"asset": "ETH", "size": 50}
        
        context = {
            "task_type": "close",
            "position_id": "pos_001"
        }
        
        result = await agent.execute("Close position", context)
        
        assert result["success"] is True
        assert "pos_001" not in agent.positions
    
    @pytest.mark.asyncio
    async def test_close_position_not_found(self, agent):
        """Test closing non-existent position"""
        context = {
            "task_type": "close",
            "position_id": "nonexistent"
        }
        
        result = await agent.execute("Close position", context)
        
        assert result["success"] is False
        assert "not found" in result["error"]
    
    @pytest.mark.asyncio
    async def test_unknown_task_type(self, agent):
        """Test handling of unknown task type"""
        context = {
            "task_type": "unknown"
        }
        
        result = await agent.execute("Unknown task", context)
        
        assert result["success"] is False
        assert "Unknown task type" in result["error"]
