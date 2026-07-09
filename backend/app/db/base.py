"""Import all models here so Alembic can discover them via Base.metadata.

Whenever you add a new model, import it in this file.
"""
from app.db.base_class import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.workout import Workout  # noqa: F401
from app.models.diet import Diet  # noqa: F401
from app.models.water import WaterIntake  # noqa: F401
from app.models.weight import WeightEntry  # noqa: F401
from app.models.goal import Goal  # noqa: F401
from app.models.account import UserAccount  # noqa: F401
from app.models.reminder import NotificationSetting, Reminder  # noqa: F401
from app.models.security_models import AuditLog, AuthToken  # noqa: F401
