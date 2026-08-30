"""Agrega todos os routers da v1."""
from fastapi import APIRouter

from app.api.v1 import auth, certifications, performance, providers, questions, sessions

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(providers.router)
api_router.include_router(certifications.router)
api_router.include_router(questions.router)
api_router.include_router(sessions.router)
api_router.include_router(performance.router)
