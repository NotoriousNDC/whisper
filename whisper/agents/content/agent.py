"""Content Agent - Generates valuable content"""

from typing import Dict, Any
from agents.base import BaseAgent


VALUE_PRODUCED_MULTIPLIER = {
    "article": 2.0,
    "thread": 1.5,
    "summary": 1.0,
    "social": 0.5,
}


class ContentAgent(BaseAgent):
    """
    Agent specializing in content creation and curation.
    
    Capabilities:
    - Write articles, threads, posts
    - Summarize long content
    - Generate marketing copy
    - Create social media content
    """
    
    def __init__(self, agent_id: str = "content_agent_001"):
        super().__init__(agent_id, "content")
    
    async def execute(self, goal: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute content creation tasks"""
        task_type = context.get("task_type", "write")
        
        if task_type == "article":
            return await self._write_article(context)
        elif task_type == "thread":
            return await self._write_thread(context)
        elif task_type == "summary":
            return await self._summarize(context)
        elif task_type == "social":
            return await self._create_social_post(context)
        else:
            return await self._generic_write(goal, context)
    
    async def _write_article(self, context: Dict) -> Dict[str, Any]:
        """Write an article on a topic"""
        topic = context.get("topic", "general")
        word_count = context.get("word_count", 500)
        
        # Placeholder for actual content generation
        # In production, this would call an LLM API
        result = {
            "success": True,
            "value": 2.0,  # Article has moderate value
            "output": {
                "title": f"Article: {topic}",
                "content": f"[Generated article about {topic} - {word_count} words]",
                "format": "article",
                "word_count": word_count
            },
            "data": {
                "topic": topic,
                "generated_at": "now"
            }
        }
        
        self.log_execution(f"article: {topic}", result)
        return result
    
    async def _write_thread(self, context: Dict) -> Dict[str, Any]:
        """Write a Twitter/X style thread"""
        topic = context.get("topic", "general")
        tweet_count = context.get("tweet_count", 5)
        
        result = {
            "success": True,
            "value": 1.5,  # Thread has moderate value
            "output": {
                "topic": topic,
                "tweets": [f"Tweet {i+1}/ {tweet_count} about {topic}" for i in range(tweet_count)],
                "total_tweets": tweet_count
            },
            "data": {
                "platform": "twitter",
                " topic": topic
            }
        }
        
        self.log_execution(f"thread: {topic}", result)
        return result
    
    async def _summarize(self, context: Dict) -> Dict[str, Any]:
        """Summarize content"""
        source = context.get("source", "")
        max_length = context.get("max_length", 200)
        
        result = {
            "success": True,
            "value": 1.0,
            "output": {
                "summary": f"[Summarized content from {source[:50]}...]",
                "original_length": len(source) if source else 0,
                "summary_length": max_length
            }
        }
        
        self.log_execution(f"summary: {source[:50]}", result)
        return result
    
    async def _create_social_post(self, context: Dict) -> Dict[str, Any]:
        """Create a social media post"""
        platform = context.get("platform", "twitter")
        message = context.get("message", "")
        
        result = {
            "success": True,
            "value": 0.5,
            "output": {
                "platform": platform,
                "post": message,
                "character_count": len(message)
            }
        }
        
        self.log_execution(f"social: {platform}", result)
        return result
    
    async def _generic_write(self, goal: str, context: Dict) -> Dict[str, Any]:
        """Generic writing task"""
        result = {
            "success": True,
            "value": 1.0,
            "output": {
                "content": f"[Generated content for: {goal}]"
            }
        }
        self.log_execution(f"generic: {goal}", result)
        return result
