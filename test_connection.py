"""Test script to verify database connection and basic functionality."""
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import get_postgres_config, get_openai_api_key
from db.connection import db_connection

def test_database_connection():
    """Test PostgreSQL database connection."""
    print("🔍 Testing PostgreSQL database connection...")
    
    try:
        # Test connection
        if db_connection.test_connection():
            print("✅ Database connection successful!")
            
            # Test getting tables
            tables = db_connection.get_all_tables()
            print(f"📋 Found {len(tables)} tables: {', '.join(tables)}")
            
            # Test getting schema for a table
            if tables:
                sample_table = tables[0]
                schema = db_connection.get_table_schema(sample_table)
                print(f"📊 Sample schema for '{sample_table}': {len(schema.get('columns', []))} columns")
            
            return True
        else:
            print("❌ Database connection failed!")
            return False
            
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return False

def test_configuration():
    """Test configuration loading."""
    print("\n🔍 Testing configuration...")
    
    try:
        # Test PostgreSQL config
        pg_config = get_postgres_config()
        print(f"✅ PostgreSQL config loaded: {pg_config['host']}:{pg_config['port']}")
        
        # Test OpenAI config
        openai_key = get_openai_api_key()
        if openai_key:
            print(f"✅ OpenAI API key configured: {openai_key[:10]}...")
        else:
            print("⚠️ OpenAI API key not configured")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def main():
    """Main test function."""
    print("🚀 Property Management Chatbot - Connection Test")
    print("=" * 50)
    
    # Test configuration
    config_ok = test_configuration()
    
    # Test database connection
    db_ok = test_database_connection()
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print(f"Configuration: {'✅ OK' if config_ok else '❌ FAILED'}")
    print(f"Database: {'✅ OK' if db_ok else '❌ FAILED'}")
    
    if config_ok and db_ok:
        print("\n🎉 All tests passed! The system is ready to use.")
        print("\nNext steps:")
        print("1. Set your OpenAI API key in the .env file")
        print("2. Run: python main_api.py (for API server)")
        print("3. Run: python main_terminal.py (for terminal interface)")
        print("4. Run: streamlit run streamlit_demo.py (for web interface)")
    else:
        print("\n⚠️ Some tests failed. Please check your configuration.")
        print("\nTroubleshooting:")
        print("1. Ensure PostgreSQL is running")
        print("2. Check your .env file configuration")
        print("3. Verify database credentials")

if __name__ == "__main__":
    main()

