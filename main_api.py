"""FastAPI server for Financial Management Chatbot."""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import logging
import json
import uuid
from datetime import datetime
import asyncio

from config import get_openai_api_key
from all_agents.text_to_sql_agent import FinancialSQLAgent
from handoffs.insight_handoff import handoff_to_insights
from db.connection import db_connection
from security.prompt_guardrails import validate_user_input, get_security_error_message

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Financial Management Chatbot API",
    description="AI-powered financial management assistant with PostgreSQL backend",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_id: str  # Required UUID string for user identification

class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str

class SessionInfo(BaseModel):
    session_id: str
    created_at: str
    message_count: int

# Global variables
sessions = {}
sql_agent = None

def get_sql_agent():
    """Get or create SQL agent instance."""
    global sql_agent
    if sql_agent is None:
        openai_api_key = get_openai_api_key()
        if not openai_api_key:
            raise HTTPException(status_code=500, detail="OpenAI API key not configured")
        sql_agent = FinancialSQLAgent(openai_api_key)
    return sql_agent

@app.on_event("startup")
async def startup_event():
    """Initialize database connection on startup."""
    try:
        # Test database connection
        if db_connection.test_connection():
            logger.info("Database connection established successfully")
        else:
            logger.error("Failed to establish database connection")
    except Exception as e:
        logger.error(f"Error during startup: {e}")

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Financial Management Chatbot API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Test database connection
        db_healthy = db_connection.test_connection()
        
        # Test OpenAI API key
        openai_healthy = bool(get_openai_api_key())
        
        return {
            "status": "healthy" if db_healthy and openai_healthy else "unhealthy",
            "database": "connected" if db_healthy else "disconnected",
            "openai": "configured" if openai_healthy else "not_configured",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint."""
    try:
        # Security validation
        temp_session_id = request.session_id or str(uuid.uuid4())
        user_identifier = str(request.user_id)
        is_safe, violations, sanitized_message = validate_user_input(request.message, user_identifier)
        
        if not is_safe:
            error_message = get_security_error_message(violations)
            logger.warning(f"Blocked unsafe input from {user_identifier}: {error_message}")
            return ChatResponse(
                response=error_message,
                session_id=temp_session_id,
                timestamp=datetime.now().isoformat()
            )
        
        # Get or create session
        session_id = request.session_id or str(uuid.uuid4())
        if session_id not in sessions:
            sessions[session_id] = {
                "created_at": datetime.now().isoformat(),
                "messages": [],
                "context": {}
            }
        
        # Update session with sanitized message
        sessions[session_id]["messages"].append({
            "role": "user",
            "content": sanitized_message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Get user context
        context = {
            "user_id": request.user_id
        }
        
        # Store context in session
        sessions[session_id]["context"] = context
        
        # Get SQL agent
        agent = get_sql_agent()
        
        # Process query with sanitized message
        response = await agent.process_query(sanitized_message, context)
        
        # Update session with response
        sessions[session_id]["messages"].append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat()
        })
        
        return ChatResponse(
            response=response,
            session_id=session_id,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Streaming chat endpoint."""
    async def generate():
        try:
            # Security validation
            temp_session_id = request.session_id or str(uuid.uuid4())
            user_identifier = str(request.user_id)
            is_safe, violations, sanitized_message = validate_user_input(request.message, user_identifier)
            
            if not is_safe:
                error_message = get_security_error_message(violations)
                logger.warning(f"Blocked unsafe input from {user_identifier}: {error_message}")
                yield f"data: {json.dumps({'error': error_message, 'session_id': temp_session_id})}\n\n"
                return
            
            # Get or create session
            session_id = request.session_id or str(uuid.uuid4())
            if session_id not in sessions:
                sessions[session_id] = {
                    "created_at": datetime.now().isoformat(),
                    "messages": [],
                    "context": {}
                }
            
            # Update session with sanitized message
            sessions[session_id]["messages"].append({
                "role": "user",
                "content": sanitized_message,
                "timestamp": datetime.now().isoformat()
            })
            
            # Get user context
            context = {
                "user_id": request.user_id
            }
            
            # Store context in session
            sessions[session_id]["context"] = context
            
            # Get SQL agent
            agent = get_sql_agent()
            
            # Process query with sanitized message
            # In a real implementation, you'd want to stream the response
            response = await agent.process_query(sanitized_message, context)
            
            # Update session with response
            sessions[session_id]["messages"].append({
                "role": "assistant",
                "content": response,
                "timestamp": datetime.now().isoformat()
            })
            
            # Stream the response
            yield f"data: {json.dumps({'response': response, 'session_id': session_id})}\n\n"
            
        except Exception as e:
            logger.error(f"Error in streaming chat: {e}")
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/plain")

@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session information."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    return {
        "session_id": session_id,
        "created_at": session["created_at"],
        "message_count": len(session["messages"]),
        "context": session["context"]
    }

@app.get("/sessions")
async def list_sessions():
    """List all sessions."""
    return [
        {
            "session_id": session_id,
            "created_at": session["created_at"],
            "message_count": len(session["messages"])
        }
        for session_id, session in sessions.items()
    ]

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del sessions[session_id]
    return {"message": "Session deleted successfully"}

@app.post("/insights")
async def get_insights(request: ChatRequest):
    """Get financial insights and analysis."""
    try:
        # Security validation
        user_identifier = str(request.user_id)
        is_safe, violations, sanitized_message = validate_user_input(request.message, user_identifier)
        
        if not is_safe:
            error_message = get_security_error_message(violations)
            logger.warning(f"Blocked unsafe insights request from {user_identifier}: {error_message}")
            return {
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }
        
        # Get user context
        context = {
            "user_id": request.user_id
        }
        
        # Get insights with sanitized message
        insights = await handoff_to_insights(sanitized_message, context)
        
        return {
            "insights": insights,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting insights: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
