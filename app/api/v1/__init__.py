"""Version 1 of the HTTP API (mounted under /api/v1)."""

from fastapi import APIRouter

from app.api.v1 import system

router = APIRouter(prefix="/api/v1")
router.include_router(system.router)
