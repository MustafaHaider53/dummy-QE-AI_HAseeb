"""Insight handoff functionality for Financial Management Chatbot."""
from typing import Dict, Any
import logging
from all_agents.insight_agent import FinancialInsightAgent
from config import get_openai_api_key

logger = logging.getLogger(__name__)


async def handoff_to_insights(user_message: str, context: Dict[str, Any] = None) -> str:
    """
    Handoff to insight agent for detailed financial analysis.
    
    Args:
        user_message (str): User's message or query
        context (Dict[str, Any]): Context information including user_id
        
    Returns:
        str: Insight analysis and recommendations
    """
    try:
        logger.info("Handing off to insight agent")
        
        # Initialize insight agent
        openai_api_key = get_openai_api_key()
        if not openai_api_key:
            return "Error: OpenAI API key not configured"
        
        insight_agent = FinancialInsightAgent(openai_api_key)
        
        # Check if user wants insights or analysis
        insight_keywords = [
            "analyze", "analysis", "insight", "insights", "recommendation", 
            "recommendations", "optimize", "optimization", "improve", 
            "suggest", "advice", "financial analysis", "cash flow analysis",
            "performance", "evaluation", "assessment"
        ]
        
        message_lower = user_message.lower()
        is_insight_request = any(keyword in message_lower for keyword in insight_keywords)
        
        if is_insight_request and context and context.get('user_id'):
            # Perform comprehensive financial analysis
            return await insight_agent.analyze_financial_data(context['user_id'])
        else:
            # Generate insights based on the specific query
            return await insight_agent.generate_insights(user_message, context)
            
    except Exception as e:
        logger.error(f"Error in insight handoff: {e}")
        return f"I apologize, but I encountered an error while generating insights: {str(e)}"
