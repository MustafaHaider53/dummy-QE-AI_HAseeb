from all_agents.text_to_sql_agent import FinancialSQLAgent
from app.settings import get_settings

settings = get_settings()


def get_sql_agent() -> FinancialSQLAgent:
    """Get or create SQL agent instance."""
    #TODO: Replace this function with orm object and write orm queries instead of direct sql to handle db connection pooling efficiently
    return FinancialSQLAgent(settings.OPENAI_API_KEY)