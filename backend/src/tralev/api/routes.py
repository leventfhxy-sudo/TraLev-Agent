from __future__ import annotations

import json

import httpx
from fastapi import APIRouter, Depends, HTTPException

from tralev.agent.deepseek_client import DeepSeekTimeoutError
from tralev.agent.orchestrator import TravelAgent
from tralev.core.config import Settings, get_settings
from tralev.models.trip import HealthResponse, TripPlanRequest, TripPlanResponse

router = APIRouter()
SettingsDependency = Depends(get_settings)


@router.get("/health", response_model=HealthResponse)
async def health(settings: Settings = SettingsDependency) -> HealthResponse:
    return HealthResponse(
        status="ok",
        model=settings.deepseek_model,
        local_only=True,
    )


@router.post("/trips/plan", response_model=TripPlanResponse)
async def plan_trip(
    request: TripPlanRequest,
    settings: Settings = SettingsDependency,
) -> TripPlanResponse:
    agent = TravelAgent(settings)
    try:
        return await agent.plan(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=502,
            detail="The model returned an invalid tool-call payload. Please try again.",
        ) from exc
    except httpx.HTTPStatusError as exc:
        status_code = exc.response.status_code
        raise HTTPException(
            status_code=502,
            detail=f"Upstream provider returned HTTP {status_code}.",
        ) from exc
    except DeepSeekTimeoutError as exc:
        raise HTTPException(
            status_code=504,
            detail=(
                "DeepSeek timed out before returning a usable response. "
                "Try again with a shorter trip brief or increase DEEPSEEK_TIMEOUT_SECONDS."
            ),
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"External request failed: {exc.__class__.__name__}.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Trip planning failed inside the backend: {exc.__class__.__name__}.",
        ) from exc
