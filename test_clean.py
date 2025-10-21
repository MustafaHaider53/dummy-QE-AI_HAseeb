"""Clean Property Management Chatbot Test Interface."""
import sys
import asyncio
from config import get_openai_api_key
from all_agents.text_to_sql_agent import PropertySQLAgent
from db.connection import db_connection

# Global context to store user_id
_global_context = {}

def set_global_context(context: dict):
    """Set global context for user_id."""
    global _global_context
    _global_context = context


class CleanPropertyChatbot:
    """Clean Property Management Chatbot without logging noise."""
    
    def __init__(self):
        self.openai_api_key = get_openai_api_key()
        if not self.openai_api_key:
            print("❌ Error: OpenAI API key not configured.")
            sys.exit(1)
        
        self.sql_agent = PropertySQLAgent(self.openai_api_key)
        self.context = {}
        
    def print_banner(self):
        """Print clean banner."""
        print("\n" + "="*60)
        print("🏠 PROPERTY MANAGEMENT ADVISORY CHATBOT")
        print("="*60)
        print("AI-powered property management advisor")
        print("Get personalized advice about your properties, expenses, income, and financial ratios!")
        print("="*60)
        print("Commands:")
        print("  /help     - Show this help message")
        print("  /user     - Set user ID")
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
        """Set user context from user ID - no validation."""
        user_id = str(user_input)
        self.context["user_id"] = user_id
        print(f"✅ User context set: User ID {user_id}")
    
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
                return True
            else:
                print("❌ Please enter a valid user ID.")
    
    async def process_query(self, user_message: str):
        """Process a user query."""
        try:
            response = await self.sql_agent.process_query(user_message, self.context)
            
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
            "Show me all my tenants",
            "What is my monthly income from rentals?",
            "Show me expenses by category",
            "What is my net cash flow?",
            "Show me properties with their current values",
            "What are my essential expenses?",
            "What is my debt payment total?",
            "Show me income by frequency",
            "Calculate my property ROI",
            "What's my expense-to-income ratio?",
            "Show me my financial ratios"
        ]
        
        print("\n" + "="*60)
        print("💡 EXAMPLE ADVISORY QUERIES")
        print("="*60)
        for i, example in enumerate(examples, 1):
            print(f"{i:2d}. {example}")
        print("="*60 + "\n")
    
    def run(self):
        """Run the clean chatbot interface."""
        print("🚀 Starting Property Management Advisory Chatbot...")
        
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
        
        print("💬 Start asking for property advice! Type /help for commands.\n")
        
        while True:
            try:
                # Get user input
                user_input = input("🏠 You: ").strip()
                
                # Handle commands
                if user_input.lower() == '/quit':
                    print("👋 Goodbye!")
                    break
                elif user_input.lower() == '/help':
                    self.print_banner()
                    self.show_example_queries()
                elif user_input.lower() == '/user':
                    user_id = input("Enter user ID: ").strip()
                    if user_id:
                        self.set_user_context(user_id)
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
                    asyncio.run(self.process_query(user_input))
                else:
                    continue
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")


def main():
    """Main function."""
    try:
        chatbot = CleanPropertyChatbot()
        chatbot.run()
    except Exception as e:
        print(f"❌ Failed to start chatbot: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
