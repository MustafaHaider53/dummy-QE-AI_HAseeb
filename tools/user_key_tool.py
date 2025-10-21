"""User key tool for Property Management Chatbot."""
from typing import Dict, Any, Optional
import logging
from agents import function_tool
from db.connection import db_connection

logger = logging.getLogger(__name__)


@function_tool
def fetch_user_key(user_email: str = None, user_id: str = None) -> str:
    """
    Fetch user information for context.
    
    Args:
        user_email (str, optional): User's email address
        user_id (str, optional): User's ID (supports UUID format)
        
    Returns:
        str: User information as JSON string
    """
    try:
        import json
        logger.info(f"Fetching user key for email: {user_email}, user_id: {user_id}")
        
        if user_email:
            query = """
            SELECT 
                u.id, u.email, u.first_name, u.last_name, u.household_id,
                h.name as household_name
            FROM users u
            LEFT JOIN households h ON u.household_id = h.id
            WHERE u.email = %s AND u.active = true
            """
            params = (user_email,)
        elif user_id:
            query = """
            SELECT 
                u.id, u.email, u.first_name, u.last_name, u.household_id,
                h.name as household_name
            FROM users u
            LEFT JOIN households h ON u.household_id = h.id
            WHERE u.id = %s AND u.active = true
            """
            params = (user_id,)
        else:
            # Return a default user context for demo purposes
            result = {
                "user_id": 1,
                "email": "demo@example.com",
                "first_name": "Demo",
                "last_name": "User",
                "household_id": 1,
                "household_name": "Demo Household",
                "message": "Using demo user context"
            }
            return json.dumps(result, default=str)
        
        results = db_connection.execute_query(query, params)
        
        if results and len(results) > 0:
            user_info = results[0]
            logger.info(f"Found user: {user_info['first_name']} {user_info['last_name']}")
            
            # Get user's properties
            properties_query = """
            SELECT id, name, address, purchase_price, current_value
            FROM properties
            WHERE user_id = %s
            """
            properties = db_connection.execute_query(properties_query, (user_info['id'],))
            
            user_info['properties'] = properties
            user_info['property_count'] = len(properties)
            
            return json.dumps(user_info, default=str)
        else:
            logger.warning(f"No user found for email: {user_email}, user_id: {user_id}")
            # Return a default user context so the agent can continue working
            result = {
                "user_id": 1,
                "email": "demo@example.com",
                "first_name": "Demo",
                "last_name": "User",
                "household_id": 1,
                "household_name": "Demo Household",
                "message": "Using demo user context (original user not found)"
            }
            return json.dumps(result, default=str)
            
    except Exception as e:
        logger.error(f"Error fetching user key: {e}")
        result = {
            "error": str(e),
            "message": "Error retrieving user information"
        }
        return json.dumps(result, default=str)
