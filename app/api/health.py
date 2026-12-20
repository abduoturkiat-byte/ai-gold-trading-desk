"""GET /health"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Response
from sqlalchemy.engine import Engine

from app.api.deps import get_app_settings, get_engine
from app.api.schemas import HealthResponse
from app.config import Settings
from app.db.session import check_connection
from app.meta import APP_VERSION

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(
    response: Response,
    settings: Settings = Depends(get_app_settings),
    engine: Engine = Depends(get_engine),
) -> HealthResponse:
    database_ok = check_connection(engine)
    if not database_ok:
        response.status_code = 503  # lets load balancers / monitors detect a broken instance
    return HealthResponse(
        status="ok" if database_ok else "degraded",
        version=APP_VERSION,
        database="connected" if database_ok else "unavailable",
        timestamp=datetime.now(timezone.utc),
        environment=settings.environment,
    )
