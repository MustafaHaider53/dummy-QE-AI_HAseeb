from fastapi import Depends, FastAPI

from app.dependencies import authenticate
from app.routers import chat
from db.connection import db_connection
from app.logger import logger
from contextlib import asynccontextmanager
from app.exception import CustomException, custom_exception_handler
from app.settings import get_settings
from app.db import init_primary_db
from app.firebase import async_init_firebase
from fastapi.middleware.cors import CORSMiddleware
from fastapi_pagination import add_pagination

settings = get_settings()
title="Financial Management Chatbot API",

origins = [
    # "http://localhost:8000",
    "https://dev.thequantumedge.com.au/"
    "http://localhost:3000",
    "http://localhost:5173",
]
# Define the lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle the lifespan events (startup and shutdown)."""
    await init_primary_db()
    await async_init_firebase()

    try:

        # Test database connection during startup
        if db_connection.test_connection():
            logger.info("Database connection established successfully")
        else:
            logger.error("Failed to establish database connection")
        yield  # FastAPI will pause here and continue after shutdown
    except Exception as e:
        logger.error(f"Error during startup: {e}")
    finally:
        # Handle shutdown events if needed (e.g., closing DB connections)
        logger.info("Shutdown complete")

app = FastAPI(
title="Financial Management Chatbot API",
    description="AI-powered financial management assistant with PostgreSQL backend",
    version="1",
    lifespan=lifespan,
)

version = settings.API_VERSION
app.include_router(chat.router, tags=["chat"], prefix=f"/api/v{version}/chat", dependencies=[Depends(authenticate)])

# Add Exception Handler
app.add_exception_handler(CustomException, custom_exception_handler)

# middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add apps
add_pagination(app)

@app.get("/")
async def root():
    return {"message": "Hello Bigger Applications!"}

