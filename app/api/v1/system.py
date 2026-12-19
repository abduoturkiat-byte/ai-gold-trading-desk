"""GET /api/v1/system/info"""

from fastapi import APIRouter, Depends

from app.api.deps import get_app_settings
from app.api.schemas import SystemInfoResponse
from app.config import Settings
from app.meta import ARCHITECTURE_VERSION, CURRENT_PHASE, ENABLED_MODULES, PROJECT_NAME

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/info", response_model=SystemInfoResponse)
def system_info(settings: Settings = Depends(get_app_settings)) -> SystemInfoResponse:
    return SystemInfoResponse(
        project_name=PROJECT_NAME,
        current_phase=CURRENT_PHASE,
        architecture_version=ARCHITECTURE_VERSION,
        enabled_modules=list(ENABLED_MODULES),
        database_type=settings.database_type,
    )
