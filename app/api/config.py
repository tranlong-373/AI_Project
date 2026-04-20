from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.config import PublicConfig

router = APIRouter(tags=["config"])


@router.get("/config", response_model=PublicConfig)
async def public_config(settings: Settings = Depends(get_settings)) -> PublicConfig:
    return PublicConfig.from_settings(settings)
