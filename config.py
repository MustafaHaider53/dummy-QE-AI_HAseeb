"""Configuration module for Property Management Chatbot."""
import os
from dotenv import load_dotenv

load_dotenv(verbose=True, override=True)


def get_postgres_config():
    """Securely loads PostgreSQL credentials from environment variables."""
    return {
        'host': os.getenv("POSTGRES_HOST", "localhost"),
        'port': os.getenv("POSTGRES_PORT", "5433"),
        'database': os.getenv("POSTGRES_DB", "qe"),
        'user': os.getenv("POSTGRES_USER", "sania"),
        'password': os.getenv("POSTGRES_PASSWORD", "sania"),
    }


def get_openai_api_key():
    """Get OPENAI API key from environment variable."""
    return os.getenv("OPENAI_API_KEY")


def get_database_url():
    """Get SQLAlchemy database URL for PostgreSQL."""
    config = get_postgres_config()
    return f"postgresql://{config['user']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"


# Property Management Schema Information
PROPERTY_SCHEMA = {
    "tables": {
        "users": {
            "description": "User accounts and profiles",
            "columns": ["id", "email", "password", "first_name", "last_name", "active", "is_admin", "phone_number", "created_at", "updated_at", "household_id"]
        },
        "households": {
            "description": "Household information and primary users",
            "columns": ["id", "name", "primary_user_id", "created_at", "updated_at"]
        },
        "properties": {
            "description": "Real estate properties owned by users",
            "columns": ["id", "user_id", "name", "address", "purchase_price", "current_value", "created_at", "updated_at"]
        },
        "expenses": {
            "description": "Property-related expenses and costs",
            "columns": ["id", "user_id", "property_id", "name", "amount", "category", "frequency", "is_recurring", "risk_level", "is_essential", "is_debt_payment", "created_at", "updated_at"]
        },
        "income": {
            "description": "Property-related income and revenue",
            "columns": ["id", "user_id", "property_id", "name", "amount", "category", "frequency", "is_recurring", "created_at", "updated_at"]
        },
        "tenants": {
            "description": "Tenant information for rental properties",
            "columns": ["id", "user_id", "name", "created_at", "updated_at"]
        },
        "user_groups": {
            "description": "User group assignments and permissions",
            "columns": ["id", "user_id", "tenant_id", "group", "assigned_at", "is_active", "created_at", "updated_at"]
        },
        "permissions": {
            "description": "System permissions and access rights",
            "columns": ["id", "name", "created_at", "updated_at"]
        },
        "role_permissions": {
            "description": "Role-based permission assignments",
            "columns": ["id", "role", "permission_id", "created_at", "updated_at"]
        },
        "basiq_users": {
            "description": "Basiq financial data integration users",
            "columns": ["id", "user_id", "basiq_user_id", "created_at", "updated_at"]
        }
    }
}
