"""Execute SQL query tool for Property Management Chatbot."""
from typing import Dict, List, Any
from agents import function_tool
from db.connection import db_connection
import re
import logging

logger = logging.getLogger(__name__)

# Global context to store user_id
_global_context = {}

def set_global_context(context: dict):
    """Set global context for user_id."""
    global _global_context
    _global_context = context


def validate_sql_query(query: str) -> tuple[bool, str]:
    """
    Validate SQL query for security concerns.
    
    Args:
        query: SQL query to validate
        
    Returns:
        Tuple of (is_safe, error_message)
    """
    query_upper = query.upper().strip()
    
    # Only allow SELECT statements
    if not query_upper.startswith('SELECT'):
        return False, "Only SELECT queries are allowed"
    
    # Block dangerous SQL operations
    dangerous_patterns = [
        r'\bDROP\b', r'\bDELETE\b', r'\bINSERT\b', r'\bUPDATE\b', 
        r'\bALTER\b', r'\bCREATE\b', r'\bTRUNCATE\b', r'\bEXEC\b',
        r'\bEXECUTE\b', r'\bSP_EXECUTESQL\b', r'\bXP_CMDSHELL\b',
        r'\bLOAD_FILE\b', r'\bINTO\s+OUTFILE\b', r'\bINTO\s+DUMPFILE\b',
        r'\bUNION\s+SELECT\b(?!.*WHERE.*user_id)', r'\bOR\s+1\s*=\s*1\b'
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, query_upper):
            return False, f"Query contains blocked pattern: {pattern}"
    
    # Ensure user_id filtering for security
    if 'user_id' not in query.lower():
        return False, "Query must include user_id filtering for data isolation"
    
    # Check for suspicious comment patterns
    if re.search(r'--.*|/\*.*\*/', query):
        return False, "SQL comments are not allowed"
    
    return True, ""

@function_tool
def execute_query(query: str, params: str = None) -> str:
    """
    Execute a SQL query against the PostgreSQL database.
    
    Args:
        query (str): SQL query to execute
        params (str, optional): Query parameters as JSON string
        
    Returns:
        str: Query results as JSON string
    """
    try:
        import json
        
        # Security validation of the SQL query
        is_safe, error_message = validate_sql_query(query)
        if not is_safe:
            logger.warning(f"Blocked unsafe SQL query: {error_message}")
            return json.dumps([{"error": f"Security violation: {error_message}"}], default=str)
        
        # Check if query contains :user_id placeholder and replace it
        if ':user_id' in query:
            user_id = _global_context.get('user_id', '1')  # Default to '1' as string if not set
            # Convert to string to match database column type
            user_id_str = str(user_id)
            query = query.replace(':user_id', f"'{user_id_str}'")  # Wrap in quotes for string
        
        # Parse params if provided
        parsed_params = None
        if params:
            try:
                parsed_params = json.loads(params)
            except json.JSONDecodeError:
                pass
        
        # Convert dict params to tuple for psycopg2 (only if params are actually used)
        if isinstance(parsed_params, dict) and parsed_params:
            # Extract values in order they appear in the query
            param_values = []
            for key in ['user_id', 'property_id', 'email']:  # Common parameter names
                if key in parsed_params:
                    param_values.append(parsed_params[key])
            parsed_params = tuple(param_values) if param_values else None
        
        # Log the query execution for monitoring
        logger.info(f"Executing SQL query for user {_global_context.get('user_id', 'unknown')}: {query[:100]}...")
        
        results = db_connection.execute_query(query, parsed_params)
        
        return json.dumps(results, default=str)
        
    except Exception as e:
        logger.error(f"Error executing query: {e}")
        return json.dumps([{"error": str(e), "query": query[:100] + "..."}], default=str)
