"""PostgreSQL database connection module for Property Management Chatbot."""
import psycopg2
import psycopg2.extras
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from typing import Dict, List, Any, Optional
import logging
from config import get_postgres_config, get_database_url

logger = logging.getLogger(__name__)


class PostgreSQLConnection:
    """PostgreSQL database connection handler."""
    
    def __init__(self):
        self.config = get_postgres_config()
        self.connection = None
        self.engine = None
        self.SessionLocal = None
        
    def connect(self):
        """Establish database connection."""
        try:
            self.connection = psycopg2.connect(
                host=self.config['host'],
                port=self.config['port'],
                database=self.config['database'],
                user=self.config['user'],
                password=self.config['password']
            )
            self.connection.autocommit = True
            logger.info("PostgreSQL connection established successfully")
            return self.connection
        except Exception as e:
            logger.error(f"Error connecting to PostgreSQL: {e}")
            raise
    
    def get_sqlalchemy_engine(self):
        """Get SQLAlchemy engine for ORM operations."""
        if not self.engine:
            database_url = get_database_url()
            self.engine = create_engine(database_url)
        return self.engine
    
    def get_session(self):
        """Get SQLAlchemy session."""
        if not self.SessionLocal:
            engine = self.get_sqlalchemy_engine()
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        return self.SessionLocal()
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> List[Dict]:
        """Execute a SQL query and return results."""
        try:
            if not self.connection or self.connection.closed:
                self.connect()
            
            cursor = self.connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(query, params)
            
            if query.strip().upper().startswith('SELECT'):
                results = cursor.fetchall()
                return [dict(row) for row in results]
            else:
                self.connection.commit()
                return [{"affected_rows": cursor.rowcount}]
                
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            logger.error(f"Query: {query}")
            if params:
                logger.error(f"Params: {params}")
            raise
        finally:
            if cursor:
                cursor.close()
    
    def get_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Get schema information for a specific table."""
        query = """
        SELECT 
            column_name,
            data_type,
            is_nullable,
            column_default,
            character_maximum_length
        FROM information_schema.columns 
        WHERE table_name = %s
        ORDER BY ordinal_position;
        """
        
        try:
            results = self.execute_query(query, (table_name,))
            return {
                "table_name": table_name,
                "columns": results
            }
        except Exception as e:
            logger.error(f"Error getting schema for table {table_name}: {e}")
            return {"table_name": table_name, "columns": []}
    
    def get_all_tables(self) -> List[str]:
        """Get list of all tables in the database."""
        query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' 
        AND table_type = 'BASE TABLE'
        ORDER BY table_name;
        """
        
        try:
            results = self.execute_query(query)
            return [row['table_name'] for row in results]
        except Exception as e:
            logger.error(f"Error getting table list: {e}")
            return []
    
    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            if not self.connection or self.connection.closed:
                self.connect()
            
            cursor = self.connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def close(self):
        """Close database connection."""
        if self.connection and not self.connection.closed:
            self.connection.close()
            logger.info("PostgreSQL connection closed")


# Global database connection instance
db_connection = PostgreSQLConnection()

