"""Insight Agent for Property Management Chatbot."""
from textwrap import dedent
from agents import Agent, Runner
from tools import execute_query, get_schema, fetch_user_key
import logging
import openai
import asyncio

logger = logging.getLogger(__name__)

INSIGHT_PROMPT = dedent(
    """
    You are a Financial Management Analyst. Your job is to analyze financial data and provide insights, recommendations, and financial analysis.
    
    You should focus on:
    1. Cash flow analysis and optimization
    2. Budget management and savings potential
    3. Expense management insights
    4. Investment recommendations
    5. Risk assessment
    6. Financial planning suggestions
    7. Property performance evaluation (if applicable)
    
    When analyzing data, consider:
    - Cash flow trends (positive vs negative)
    - Budget breakdown and optimization opportunities
    - Essential vs non-essential expenses
    - Debt payment impact on cash flow
    - Income optimization and diversification
    - Expense categorization and reduction opportunities
    - Savings potential and financial goals
    - Property appreciation vs expenses (if applicable)
    
    Provide actionable insights and recommendations based on the data analysis.
    """
)


class FinancialInsightAgent:
    """Financial Management Insight Agent."""
    
    def __init__(self, openai_api_key: str):
        # Set the OpenAI API key globally
        openai.api_key = openai_api_key
        
        self.agent = Agent(
            name="financial_insight_agent",
            instructions=INSIGHT_PROMPT,
            tools=[execute_query, get_schema, fetch_user_key],
            model="gpt-4o-mini"
        )
    
    async def analyze_financial_data(self, user_id: str) -> str:
        """
        Analyze financial data for a user and provide insights.
        
        Args:
            user_id (str): User ID to analyze (supports UUID format)
            
        Returns:
            str: Financial insights and analysis
        """
        try:
            logger.info(f"Analyzing financial data for user: {user_id}")
            
            # Get comprehensive financial analysis
            analysis_query = f"""
            WITH financial_summary AS (
                SELECT 
                    (SELECT COALESCE(SUM(amount), 0) FROM income WHERE user_id = {user_id} AND is_recurring = true) as total_recurring_income,
                    (SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = {user_id} AND is_recurring = true) as total_recurring_expenses,
                    (SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = {user_id} AND is_essential = true) as total_essential_expenses,
                    (SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = {user_id} AND is_debt_payment = true) as total_debt_payments,
                    (SELECT COUNT(*) FROM properties WHERE user_id = {user_id}) as property_count,
                    (SELECT COALESCE(SUM(current_value - purchase_price), 0) FROM properties WHERE user_id = {user_id}) as total_appreciation
            )
            SELECT 
                total_recurring_income,
                total_recurring_expenses,
                total_essential_expenses,
                total_debt_payments,
                property_count,
                total_appreciation,
                (total_recurring_income - total_recurring_expenses) as net_cash_flow,
                CASE 
                    WHEN (total_recurring_income - total_recurring_expenses) > 0 THEN 'Positive'
                    ELSE 'Negative'
                END as cash_flow_status
            FROM financial_summary
            """
            
            results = execute_query(analysis_query)
            
            if results and len(results) > 0:
                data = results[0]
                
                # Create analysis message
                analysis_message = f"""
                Financial Analysis for User {user_id}:
                
                📊 CASH FLOW ANALYSIS:
                • Monthly Income: ${data['total_recurring_income']:,.2f}
                • Monthly Expenses: ${data['total_recurring_expenses']:,.2f}
                • Net Cash Flow: ${data['net_cash_flow']:,.2f} ({data['cash_flow_status']})
                
                💰 EXPENSE BREAKDOWN:
                • Essential Expenses: ${data['total_essential_expenses']:,.2f}
                • Debt Payments: ${data['total_debt_payments']:,.2f}
                
                🏠 PROPERTY PORTFOLIO:
                • Number of Properties: {data['property_count']}
                • Total Appreciation: ${data['total_appreciation']:,.2f}
                
                Please analyze this data and provide insights on:
                1. Cash flow optimization opportunities
                2. Expense reduction strategies
                3. Property performance evaluation
                4. Investment recommendations
                5. Risk assessment
                """
                
                # Run insight analysis using Runner.run() like the original project
                result = await Runner.run(self.agent, analysis_message, max_turns=15)
                return result.final_output
            else:
                return "Unable to retrieve financial data for analysis."
                
        except Exception as e:
            logger.error(f"Error analyzing financial data: {e}")
            return f"I apologize, but I encountered an error while analyzing your financial data: {str(e)}"
    
    async def generate_insights(self, user_message: str, context: dict = None) -> str:
        """
        Generate insights based on user query and context.
        
        Args:
            user_message (str): User's question or request for insights
            context (dict): Context information including user_id
            
        Returns:
            str: Insights and analysis
        """
        try:
            logger.info(f"Generating insights for: {user_message}")
            
            # Add context to the message if available
            if context and context.get('user_id'):
                message_with_context = f"User ID: {context['user_id']}. Request: {user_message}"
            else:
                message_with_context = user_message
            
            # Run the agent using Runner.run() like the original project
            result = await Runner.run(self.agent, message_with_context, max_turns=15)
            
            logger.info(f"Insights generated successfully")
            return result.final_output
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return f"I apologize, but I encountered an error while generating insights: {str(e)}"
