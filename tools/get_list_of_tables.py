"""Get list of tables tool for Property Management Chatbot."""
from typing import List, Dict, Any
import logging
from agents import function_tool
from db.connection import db_connection
from config import PROPERTY_SCHEMA

logger = logging.getLogger(__name__)


@function_tool
def list_tables() -> str:
    """
    Get list of all tables in the database with their descriptions.
    
    Returns:
        str: List of tables with descriptions as JSON string
    """
    try:
        import json
        logger.info("Getting list of all tables")
        
        # Get tables from database
        db_tables = db_connection.get_all_tables()
        
        # Combine with predefined schema information
        tables_info = []
        for table_name in db_tables:
            table_info = {
                "table_name": table_name,
                "description": f"Database table: {table_name}",
                "has_schema_info": False
            }
            
            # Check if we have predefined schema info
            if table_name in PROPERTY_SCHEMA["tables"]:
                table_info["description"] = PROPERTY_SCHEMA["tables"][table_name]["description"]
                table_info["has_schema_info"] = True
                table_info["columns"] = PROPERTY_SCHEMA["tables"][table_name]["columns"]
            
            tables_info.append(table_info)
        
        logger.info(f"Found {len(tables_info)} tables")
        return json.dumps(tables_info, default=str)
        
    except Exception as e:
        logger.error(f"Error getting list of tables: {e}")
        return json.dumps([{"error": str(e)}], default=str)
