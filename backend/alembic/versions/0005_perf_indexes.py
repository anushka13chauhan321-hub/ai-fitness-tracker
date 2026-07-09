"""performance: composite (user_id, date) indexes for analytics queries

Revision ID: 0005_perf_indexes
Revises: 0004_module4
Create Date: 2026-06-15 00:00:00

The dashboard and analytics endpoints repeatedly filter by user_id together with
a date column. These composite indexes let PostgreSQL satisfy those range scans
from a single index instead of filtering a user_id-only index.
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0005_perf_indexes"
down_revision: Union[str, None] = "0004_module4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_INDEXES = [
    ("ix_workouts_user_date", "workouts", ["user_id", "workout_date"]),
    ("ix_diets_user_date", "diets", ["user_id", "date"]),
    ("ix_water_intakes_user_date", "water_intakes", ["user_id", "date"]),
    ("ix_weight_entries_user_date", "weight_entries", ["user_id", "date"]),
    ("ix_goals_user_status", "goals", ["user_id", "status"]),
]


def upgrade() -> None:
    for name, table, cols in _INDEXES:
        op.create_index(name, table, cols)


def downgrade() -> None:
    for name, table, _cols in _INDEXES:
        op.drop_index(name, table_name=table)
