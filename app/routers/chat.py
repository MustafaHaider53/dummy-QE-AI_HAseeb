from fastapi import Request
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.db import get_readonly_session, get_primary_session
from fastapi import HTTPException, Depends, APIRouter, Body, Query
from fastapi.responses import StreamingResponse, JSONResponse
from firebase_admin import auth
from app.enums import TokenScope
import json
import uuid
from datetime import datetime
from app.settings import get_settings
from app.schema import chat as schema
from all_agents.text_to_sql_agent import FinancialSQLAgent
from handoffs.insight_handoff import handoff_to_insights
from db.connection import db_connection
from main_api import sql_agent
from security.prompt_guardrails import validate_user_input, get_security_error_message
from app.logger import logger
from app.models.readonly import User, Group
from app.tasks import process_query
from app.models.managed.chat import Message
from fastapi_pagination.ext.sqlalchemy import paginate
from fastapi_pagination import Params


settings = get_settings()
sessions = {}

def get_sql_agent():
    """Get or create SQL agent instance."""
    global sql_agent
    if sql_agent is None:
        openai_api_key = settings.OPENAI_API_KEY
        if not openai_api_key:
            raise HTTPException(status_code=500, detail="OpenAI API key not configured")
        sql_agent = FinancialSQLAgent(openai_api_key)
    return sql_agent


router = APIRouter()


@router.get("/health")
async def health_check(payload = Body(...)):
    """Health check endpoint."""
    try:

        db_healthy = db_connection.test_connection()

        # Test OpenAI API key
        openai_healthy = bool(settings.OPENAI_API_KEY)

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


@router.post("/" )
async def chat(request: Request, data: schema.ChatRequest,  ):
    """Main chat endpoint."""
    # Security validation
    user_id = request.state.user.id
    is_safe, violations, sanitized_message = validate_user_input(data.message, user_id)

    if not is_safe:
        error_message = get_security_error_message(violations)
        logger.warning(f"Blocked unsafe input from {user_id}: {error_message}")
        return schema.ChatResponse(
            response=error_message,
            session_id=user_id,
            timestamp=datetime.now().isoformat()
        )

    context = {
        "user_id": user_id,
        "content": sanitized_message,
    }
    process_query.delay(sanitized_message, context)
    return JSONResponse(content=None, status_code = 200)


@router.get("/{id}", response_model=schema.MessageSchema )
async def chat(request: Request,id: int, session: AsyncSession = Depends(get_primary_session)):
    """
    List chat between user and chatbot
    """
    # message = await session.get(Message, id, User.id==request.state.user.id)
    queryset = select(Message).where(Message.id==id,Message.user == request.state.user.id)
    message = await session.exec(queryset)
    message = message.first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    return message

@router.get("/", response_model=schema.MessageListSchema)
async def chat(
    request: Request,
    session: AsyncSession = Depends(get_primary_session),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=20),
):
    """
    List chat between user and chatbot
    """
    params = Params(page=page, size=size)
    queryset = select(Message).where(Message.user == request.state.user.id).order_by(Message.created_at.desc())
    data = await paginate(session, queryset, params=params)
    return data

@router.post("/insights")
async def get_insights(request: schema.ChatRequest):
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

@router.post("/firebase_token")
async def get_insights(request: Request, session: AsyncSession = Depends(get_readonly_session)):
    user_id : str = request.state.user.id
    logger.info(f"Firebase Token for {user_id}")
    statement = select(Group.tenant_id).where(Group.user_id == user_id)
    tenants = await session.exec(statement)
    tenants = {tenant_id : True for tenant_id in tenants.all()}
    logger.info(f"Creating Custom Token for user: {user_id} tenants: {tenants}")

    data : bytes = auth.create_custom_token(
        user_id,
        developer_claims={
            "id": user_id,
            "tenants": tenants,
        }
    )
    return JSONResponse({"token":data.decode('utf-8')})
