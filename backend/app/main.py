from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.routers import auth, accounts, emails, ai


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Kathy - Personal Email Assistant",
    description="AI-powered email assistant with Gmail and Outlook integration",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3003"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(emails.router)
app.include_router(ai.router)


@app.get("/")
async def root():
    return {"message": "Kathy Email Assistant API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
