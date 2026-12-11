import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import engine, Base
from backend.routers import auth, users, account, transactions

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Simple Mobile Banking API",
    description="Educational demo backend for simple mobile banking application.",
    version="1.0.0"
)

# Enable CORS for frontend/mobile app requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(account.router)
app.include_router(transactions.router)

@app.get("/")
def root():
    return {
        "message": "Welcome to Simple Mobile Banking API",
        "docs": "/docs",
        "status": "online"
    }
