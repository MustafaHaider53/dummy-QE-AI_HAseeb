"""Streamlit frontend for Financial Management Chatbot."""
import streamlit as st
import requests
import json
import time
from datetime import datetime
from typing import Dict, Any, List
from security.prompt_guardrails import validate_user_input, get_security_error_message

# Page configuration
st.set_page_config(
    page_title="Financial Management Chatbot",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border-left: 4px solid #1f77b4;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left-color: #2196f3;
    }
    .assistant-message {
        background-color: #f3e5f5;
        border-left-color: #9c27b0;
    }
    .sidebar-header {
        font-size: 1.2rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .example-query {
        padding: 0.5rem;
        margin: 0.25rem 0;
        background-color: #f0f0f0;
        border-radius: 0.25rem;
        cursor: pointer;
        transition: background-color 0.2s;
    }
    .example-query:hover {
        background-color: #e0e0e0;
    }
    /* Fix chat input positioning and center it */
    .stChatInput {
        position: fixed !important;
        bottom: 0 !important;
        left: 55% !important;  /* Change this value */
        transform: translateX(-50%) !important;
        width: 75% !important;
        max-width: 800px !important;
        background: white !important;
        padding: 1rem !important;
        border-top: 1px solid #e0e0e0 !important;
        z-index: 1000 !important;
        box-shadow: 0 -2px 10px rgba(0,0,0,0.1) !important;
    }
</style>
""", unsafe_allow_html=True)

# API configuration
API_BASE_URL = "http://localhost:8000"

def check_api_health():
    """Check if the API is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200, response.json()
    except:
        return False, None

def send_chat_message(message: str, session_id: str = None, user_email: str = None, user_id: str = None):
    """Send a chat message to the API."""
    try:
        payload = {
            "message": message,
            "session_id": session_id
        }
        
        if user_email:
            payload["user_email"] = user_email
        elif user_id:
            payload["user_id"] = user_id
        
        response = requests.post(f"{API_BASE_URL}/chat", json=payload, timeout=30)
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"Error sending message: {str(e)}")
        return None

def get_insights(user_email: str = None, user_id: str = None):
    """Get financial insights."""
    try:
        payload = {
            "message": "Analyze my financial data and provide insights"
        }
        
        if user_email:
            payload["user_email"] = user_email
        elif user_id:
            payload["user_id"] = user_id
        
        response = requests.post(f"{API_BASE_URL}/insights", json=payload, timeout=30)
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"Error getting insights: {str(e)}")
        return None

def main():
    """Main application function."""
    
    # Header
    st.markdown('<h1 class="main-header">💰 Financial Management Chatbot</h1>', unsafe_allow_html=True)
    
    # Check API health
    api_healthy, health_data = check_api_health()
    
    if not api_healthy:
        st.error("⚠️ API server is not running. Please start the API server first.")
        st.info("To start the API server, run: `python main_api.py`")
        return
    
    # Sidebar
    with st.sidebar:
        st.markdown('<div class="sidebar-header">⚙️ Configuration</div>', unsafe_allow_html=True)
        
        # User identification
        user_option = st.selectbox(
            "User Identification",
            ["Email", "User ID", "Demo Mode"]
        )
        
        user_email = None
        user_id = None
        
        if user_option == "Email":
            user_email = st.text_input("User Email", placeholder="user@example.com")
        elif user_option == "User ID":
            user_id_input = st.text_input("User ID", placeholder="1")
            if user_id_input:
                # Accept any user ID format (including UUIDs)
                user_id = user_id_input.strip()
                if not user_id:
                    st.error("Please enter a valid User ID")
                    user_id = None
        else:
            st.info("Demo mode - using default user context")
        
        st.markdown("---")
        
        # Example queries
        st.markdown('<div class="sidebar-header">💡 Example Queries</div>', unsafe_allow_html=True)
        
        example_queries = [
            "What are my total monthly expenses?",
            "Show me all my properties",
            "What is my monthly income from rentals?",
            "Show me expenses by category",
            "What is my net cash flow?",
            "Show me properties with their current values",
            "What are my essential expenses?",
            "Show me my budget breakdown",
            "What is my debt payment total?",
            "Show me income by frequency",
            "Show me my savings potential",
            "What are my non-essential expenses?"
        ]
        
        for query in example_queries:
            if st.button(query, key=f"example_{query}", help="Click to use this example"):
                st.session_state.user_input = query
                st.rerun()
        
        st.markdown("---")
        
        # API Health Status
        st.markdown('<div class="sidebar-header">🔍 System Status</div>', unsafe_allow_html=True)
        
        if health_data:
            status_color = "🟢" if health_data.get("status") == "healthy" else "🔴"
            st.write(f"{status_color} API: {health_data.get('status', 'unknown')}")
            st.write(f"🗄️ Database: {health_data.get('database', 'unknown')}")
            st.write(f"🤖 OpenAI: {health_data.get('openai', 'unknown')}")
        
        # Get Insights Button
        st.markdown("---")
        if st.button("📊 Get Financial Insights", type="primary"):
            with st.spinner("Generating financial insights..."):
                insights_data = get_insights(user_email, user_id)
                if insights_data:
                    st.session_state.insights = insights_data.get("insights", "No insights available")
                    st.rerun()
    
    # Main chat area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        if "session_id" not in st.session_state:
            st.session_state.session_id = None
        
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Display insights if available
        if "insights" in st.session_state:
            with st.expander("📊 Financial Insights", expanded=True):
                st.markdown(st.session_state.insights)
            # Clear insights after displaying
            del st.session_state.insights
        
        # Chat input
        if prompt := st.chat_input("Ask about your finances, expenses, income, budget..."):
            # Security validation
            user_identifier = user_email or str(user_id) if user_id else "streamlit_user"
            is_safe, violations, sanitized_prompt = validate_user_input(prompt, user_identifier)
            
            if not is_safe:
                error_message = get_security_error_message(violations)
                st.error(f"Security Warning: {error_message}")
                return
            
            # Add user message to chat history (use sanitized version)
            st.session_state.messages.append({"role": "user", "content": sanitized_prompt})
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(sanitized_prompt)
            
            # Get response from API
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response_data = send_chat_message(
                        sanitized_prompt, 
                        st.session_state.session_id,
                        user_email,
                        user_id
                    )
                    
                    if response_data:
                        response = response_data.get("response", "Sorry, I couldn't process your request.")
                        st.session_state.session_id = response_data.get("session_id")
                        
                        # Add assistant message to chat history
                        st.session_state.messages.append({"role": "assistant", "content": response})
                        
                        # Display response
                        st.markdown(response)
                    else:
                        st.error("Failed to get response from API")
    
    with col2:
        # Quick actions
        st.markdown('<div class="sidebar-header">⚡ Quick Actions</div>', unsafe_allow_html=True)
        
        if st.button("🔄 New Session", help="Start a new conversation"):
            st.session_state.messages = []
            st.session_state.session_id = None
            st.rerun()
        
        if st.button("🗑️ Clear Chat", help="Clear chat history"):
            st.session_state.messages = []
            st.rerun()
        
        # Session info
        if st.session_state.session_id:
            st.markdown("---")
            st.markdown('<div class="sidebar-header">📋 Session Info</div>', unsafe_allow_html=True)
            st.write(f"Session ID: {st.session_state.session_id[:8]}...")
            st.write(f"Messages: {len(st.session_state.messages)}")

if __name__ == "__main__":
    main()

