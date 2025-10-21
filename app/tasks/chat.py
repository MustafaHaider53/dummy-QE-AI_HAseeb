from sqlmodel.ext.asyncio.session import AsyncSession

from app.worker import celery
from app.agents import get_sql_agent
from app.logger import logger
from app.dependencies.firebase import FirebaseClient
from app.enums import Event
import asyncio
from app.db import celery_primary_session
from app.models.managed.chat import Message

def save_message(msg: str, result:str, context: dict = None):
    with celery_primary_session() as session:
        user_query = Message(user = context['user_id'], message=msg, is_bot=False)
        chatbot_reply = Message(user=context['user_id'], message=result, is_bot=True)
        session.add(user_query)
        session.add(chatbot_reply)
        session.commit()
        session.refresh(chatbot_reply)
    return chatbot_reply


async def chat_query(msg: str, context: dict = None) -> str:
    agent = get_sql_agent()
    return await agent.process_query(msg, context)

@celery.task(name="process_query")
def process_query(msg : str, context : dict):
    loop = asyncio.get_event_loop()
    reply: str = loop.run_until_complete(chat_query(msg, context))
    message = save_message(msg= msg, result= reply, context = context )
    FirebaseClient.send(event=Event.CHAT, message={"id":message.id}, id=context['user_id'], node = f"users/{context['user_id']}")
    return message.__str__()