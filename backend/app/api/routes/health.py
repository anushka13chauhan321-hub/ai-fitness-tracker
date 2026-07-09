"""BMI / BMR / recommendation endpoints (JWT-protected)."""
from fastapi import APIRouter, Depends

from app.api.deps import get_current_active_user
from app.models.user import User
from app.schemas.health import HealthMetricsRequest, HealthMetricsResponse
from app.services import health_service

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.post("/calculate", response_model=HealthMetricsResponse)
def calculate_metrics(
    payload: HealthMetricsRequest,
    current_user: User = Depends(get_current_active_user),
):
    """Compute BMI, BMR, body status, and daily recommendations."""
    return health_service.calculate(payload)
