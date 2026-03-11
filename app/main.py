import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# --------------------------------------------------
# Load environment variables
# --------------------------------------------------

load_dotenv()

# Ensure LangSmith tracing is enabled
os.environ["LANGSMITH_TRACING"] = os.getenv("LANGSMITH_TRACING", "true")
os.environ["LANGSMITH_API_KEY"] = os.getenv("LANGSMITH_API_KEY", "")
os.environ["LANGSMITH_PROJECT"] = os.getenv("LANGSMITH_PROJECT", "langgraph-yelp-agent")

# --------------------------------------------------
# Create FastAPI app
# --------------------------------------------------

app = FastAPI(
    title="LangGraph Yelp Agent",
    description="AI chatbot that finds places using Yelp API with LangGraph + LangSmith observability",
    version="1.0.0",
)

# --------------------------------------------------
# CORS configuration (React frontend)
# --------------------------------------------------

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# Import API routers
# --------------------------------------------------

from app.api.chat import router as chat_router

app.include_router(chat_router)

# --------------------------------------------------
# Health check endpoint
# --------------------------------------------------

@app.get("/")
async def root():
    return {
        "service": "LangGraph Yelp Agent",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {
        "status": "ok"
    }