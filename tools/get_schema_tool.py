"""Get schema tool for Property Management Chatbot."""
from typing import Dict, Any
import logging
from agents import function_tool
from db.connection import db_connection
from config import PROPERTY_SCHEMA

logger = logging.getLogger(__name__)


@function_tool
def get_schema(table_name: str) -> str:
    """
    Get schema information for a specific table.
    
    Args:
        table_name (str): Name of the table to get schema for
        
    Returns:
        str: Schema information as JSON string
    """
    try:
        import json
        logger.info(f"Getting schema for table: {table_name}")
        
        # First check if table exists in our predefined schema
        if table_name in PROPERTY_SCHEMA["tables"]:
            table_info = PROPERTY_SCHEMA["tables"][table_name]
            logger.info(f"Found table {table_name} in predefined schema")
            
            # Get detailed schema from database
            db_schema = db_connection.get_table_schema(table_name)
            
            result = {
                "table_name": table_name,
                "description": table_info["description"],
                "columns": table_info["columns"],
                "db_schema": db_schema["columns"]
            }
        else:
            # Get schema directly from database
            db_schema = db_connection.get_table_schema(table_name)
            logger.info(f"Retrieved schema for table {table_name} from database")
            
            result = {
                "table_name": table_name,
                "description": f"Database table: {table_name}",
                "columns": [col["column_name"] for col in db_schema["columns"]],
                "db_schema": db_schema["columns"]
            }
        
        return json.dumps(result, default=str)
            
    except Exception as e:
        logger.error(f"Error getting schema for table {table_name}: {e}")
        result = {
            "table_name": table_name,
            "error": str(e),
            "description": "Error retrieving schema",
            "columns": [],
            "db_schema": []
        }
        return json.dumps(result, default=str)
