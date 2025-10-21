"""RAG examples tool for Property Management Chatbot - COMMENTED OUT."""
# from typing import List, Dict, Any
# import logging
# import json
# import os

# logger = logging.getLogger(__name__)


# def get_rag_examples(user_question: str) -> List[Dict[str, Any]]:
    """
    Get relevant RAG examples for property management queries.
    
    Args:
        user_question (str): The user's question to find relevant examples for
        
    Returns:
        List[Dict[str, Any]]: List of relevant examples
    """
    # RAG functionality commented out - returning empty list
    return []
    
    # try:
    #     logger.info(f"Getting RAG examples for question: {user_question}")
        
    #     # Define property management specific examples
    #     examples = [
            {
                "question": "What are my total monthly expenses?",
                "sql": "SELECT SUM(amount) as total_expenses FROM expenses WHERE is_recurring = true",
                "description": "Calculate total recurring monthly expenses"
            },
            {
                "question": "Show me all my properties",
                "sql": "SELECT name, address, purchase_price, current_value FROM properties",
                "description": "List all properties with basic information"
            },
            {
                "question": "What is my monthly income from rentals?",
                "sql": "SELECT SUM(amount) as total_rental_income FROM income WHERE category = 'rental' AND is_recurring = true",
                "description": "Calculate total recurring rental income"
            },
            {
                "question": "Show me expenses by category",
                "sql": "SELECT category, SUM(amount) as total_amount FROM expenses GROUP BY category ORDER BY total_amount DESC",
                "description": "Group expenses by category with totals"
            },
            {
                "question": "What is my net cash flow?",
                "sql": """
                SELECT 
                    (SELECT COALESCE(SUM(amount), 0) FROM income WHERE is_recurring = true) as total_income,
                    (SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE is_recurring = true) as total_expenses,
                    (SELECT COALESCE(SUM(amount), 0) FROM income WHERE is_recurring = true) - 
                    (SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE is_recurring = true) as net_cash_flow
                """,
                "description": "Calculate net cash flow (income - expenses)"
            },
            {
                "question": "Show me properties with their current values",
                "sql": "SELECT name, address, purchase_price, current_value, (current_value - purchase_price) as appreciation FROM properties",
                "description": "Show property values and appreciation"
            },
            {
                "question": "What are my essential expenses?",
                "sql": "SELECT name, amount, category FROM expenses WHERE is_essential = true ORDER BY amount DESC",
                "description": "List essential expenses"
            },
            {
                "question": "Show me my tenants",
                "sql": "SELECT t.name as tenant_name, p.name as property_name FROM tenants t JOIN properties p ON t.user_id = p.user_id",
                "description": "List tenants and their associated properties"
            },
            {
                "question": "What is my debt payment total?",
                "sql": "SELECT SUM(amount) as total_debt_payments FROM expenses WHERE is_debt_payment = true",
                "description": "Calculate total debt payments"
            },
            {
                "question": "Show me income by frequency",
                "sql": "SELECT frequency, SUM(amount) as total_amount FROM income GROUP BY frequency",
                "description": "Group income by frequency (monthly, yearly, etc.)"
            }
        ]
        
        # Simple keyword matching for relevance
        # question_lower = user_question.lower()
        # relevant_examples = []
        
        # for example in examples:
        #     example_question = example["question"].lower()
        #     if any(keyword in question_lower for keyword in ["expense", "income", "property", "cash flow", "debt", "tenant", "rental", "value", "category"]):
        #         relevant_examples.append(example)
        
        # # If no specific matches, return general examples
        # if not relevant_examples:
        #     relevant_examples = examples[:3]
        
        # logger.info(f"Found {len(relevant_examples)} relevant examples")
        # return relevant_examples
        
    # except Exception as e:
    #     logger.error(f"Error getting RAG examples: {e}")
    #     return [{"error": str(e)}]
