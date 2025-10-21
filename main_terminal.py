"""Terminal interface for Property Management Chatbot."""
import logging
import sys
import json
from typing import Dict, Any, Optional
from datetime import datetime

from config import get_openai_api_key
from all_agents.text_to_sql_agent import FinancialSQLAgent
from handoffs.insight_handoff import handoff_to_insights
from db.connection import db_connection
from security.prompt_guardrails import validate_user_input, get_security_error_message

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/terminal_{datetime.now().strftime("%d-%m-%Y")}.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class FinancialManagementTerminal:
    """Terminal interface for Financial Management Chatbot."""
    
    def __init__(self):
        self.openai_api_key = get_openai_api_key()
        if not self.openai_api_key:
            print("❌ Error: OpenAI API key not configured. Please set OPENAI_API_KEY environment variable.")
            sys.exit(1)
        
        self.sql_agent = FinancialSQLAgent(self.openai_api_key)
        self.context = {}
        self.session_id = None
        
    def print_banner(self):
        """Print application banner."""
        print("\n" + "="*60)
        print("💰 FINANCIAL MANAGEMENT ADVISORY CHATBOT")
        print("="*60)
        print("AI-powered financial management advisor")
        print("Get personalized advice about your finances, expenses, income, budget, and savings!")
        print("="*60)
        print("Commands:")
        print("  /help     - Show this help message")
        print("  /user     - Set user email or ID")
        print("  /insights - Get financial insights")
        print("  /clear    - Clear conversation context")
        print("  /quit     - Exit the application")
        print("="*60 + "\n")
    
    def test_connection(self):
        """Test database connection."""
        try:
            if db_connection.test_connection():
                print("✅ Database connection successful")
                return True
            else:
                print("❌ Database connection failed")
                return False
        except Exception as e:
            print(f"❌ Database connection error: {e}")
            return False
    
    def set_user_context(self, user_input: str):
        """Set user context from user ID."""
        try:
            # Accept any user ID format (including UUIDs)
            user_id = user_input.strip()
            if user_id:  # Just check if it's not empty
                self.context["user_id"] = user_id
                print(f"✅ User context set: User ID {user_id}")
            else:
                print("❌ Invalid user ID. Please provide a valid ID.")
                
        except Exception as e:
            print(f"❌ Error setting user context: {e}")
    
    def get_user_id_at_startup(self):
        """Get user ID at startup."""
        print("🔐 USER AUTHENTICATION")
        print("="*60)
        print("Please enter your user ID to access your personalized property data:")
        print("="*60)
        
        while True:
            user_input = input("Enter your user ID: ").strip()
            if user_input:
                self.set_user_context(user_input)
                if self.context.get("user_id"):
                    return True
                else:
                    print("❌ Invalid user ID. Please try again.")
            else:
                print("❌ Please enter a valid user ID.")
    
    async def get_insights(self):
        """Get financial insights for the current user."""
        if not self.context.get("user_id"):
            print("❌ Please set a user context first using /user")
            return
        
        try:
            print("🔍 Generating financial insights...")
            insights = await handoff_to_insights("Analyze my financial data and provide insights", self.context)
            print("\n" + "="*60)
            print("📊 FINANCIAL INSIGHTS")
            print("="*60)
            print(insights)
            print("="*60 + "\n")
        except Exception as e:
            print(f"❌ Error generating insights: {e}")
    
    async def process_query(self, user_message: str):
        """Process a user query."""
        try:
            # Security validation
            user_identifier = str(self.context.get("user_id", "terminal_user"))
            is_safe, violations, sanitized_message = validate_user_input(user_message, user_identifier)
            
            if not is_safe:
                error_message = get_security_error_message(violations)
                print(f"❌ Security Warning: {error_message}")
                return
            
            print("🤔 Processing your query...")
            response = await self.sql_agent.process_query(sanitized_message, self.context)
            
            print("\n" + "="*60)
            print("💬 RESPONSE")
            print("="*60)
            print(response)
            print("="*60 + "\n")
            
        except Exception as e:
            print(f"❌ Error processing query: {e}")
    
    def show_example_queries(self):
        """Show example queries."""
        examples = [
            "Show me all my properties",
            "What are my total monthly expenses?",
            "List all my income sources",
            "Get all my expenses with risk levels",
            "Show me my budget breakdown",
            "What is my monthly income from rentals?",
            "Show me expenses by category",
            "What is my net cash flow?",
            "Show me properties with their current values",
            "What are my essential expenses?",
            "What is my debt payment total?",
            "Show me income by frequency",
            "Calculate my property ROI",
            "What's my expense-to-income ratio?",
            "Show me my savings potential",
            "What are my non-essential expenses?",
            "Show me my financial ratios"
        ]
        
        print("\n" + "="*60)
        print("💡 EXAMPLE ADVISORY QUERIES")
        print("="*60)
        for i, example in enumerate(examples, 1):
            print(f"{i:2d}. {example}")
        print("="*60 + "\n")
    
    def run(self):
        """Run the terminal interface."""
        print("🚀 Starting Financial Management Advisory Chatbot...")
        
        # Test database connection
        if not self.test_connection():
            print("⚠️  Running without database connection. Some features may not work.")
        
        # Print banner
        self.print_banner()
        
        # Get user ID at startup
        if not self.get_user_id_at_startup():
            print("❌ Failed to set user context. Exiting.")
            return
        
        # Show example queries
        self.show_example_queries()
        
        print("💬 Start asking for financial advice! Type /help for commands.\n")
        
        while True:
            try:
                # Get user input
                user_input = input("💰 You: ").strip()
                
                # Handle commands
                if user_input.lower() == '/quit':
                    print("👋 Goodbye!")
                    break
                elif user_input.lower() == '/help':
                    self.print_banner()
                    self.show_example_queries()
                elif user_input.lower() == '/user':
                    user_email_or_id = input("Enter user ID: ").strip()
                    if user_email_or_id:
                        self.set_user_context(user_email_or_id)
                elif user_input.lower() == '/insights':
                    import asyncio
                    asyncio.run(self.get_insights())
                elif user_input.lower() == '/clear':
                    self.context = {}
                    print("✅ Conversation context cleared")
                elif user_input.lower() == '/examples':
                    self.show_example_queries()
                elif user_input.startswith('/'):
                    print(f"❌ Unknown command: {user_input}")
                    print("Type /help for available commands")
                elif user_input:
                    # Process regular query
                    import asyncio
                    asyncio.run(self.process_query(user_input))
                else:
                    continue
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                logger.error(f"Unexpected error in terminal: {e}")


def main():
    """Main function."""
    try:
        terminal = FinancialManagementTerminal()
        terminal.run()
    except Exception as e:
        print(f"❌ Failed to start terminal: {e}")
        logger.error(f"Failed to start terminal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
