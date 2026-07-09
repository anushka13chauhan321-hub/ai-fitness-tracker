"""module 2: workouts, diets, water_intakes, weight_entries

Revision ID: 0002_module2
Revises: 0001_users
Create Date: 2026-02-01 00:00:00

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002_module2"
down_revision: Union[str, None] = "0001_users"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _timestamps():
    return (
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )


def upgrade() -> None:
    # ── workouts ────────────────────────────────────────────
    op.create_table(
        "workouts",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("exercise_name", sa.String(length=255), nullable=False),
        sa.Column("category", sa.String(length=100), nullable=False),
        sa.Column("sets", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("reps", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("weight", sa.Float(), nullable=False, server_default="0"),
        sa.Column(
            "duration_minutes",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "calories_burned", sa.Float(), nullable=False, server_default="0"
        ),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("workout_date", sa.Date(), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
    )
    op.create_index("ix_workouts_id", "workouts", ["id"])
    op.create_index("ix_workouts_user_id", "workouts", ["user_id"])
    op.create_index("ix_workouts_category", "workouts", ["category"])
    op.create_index("ix_workouts_workout_date", "workouts", ["workout_date"])

    # ── diets ───────────────────────────────────────────────
    op.create_table(
        "diets",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("meal_type", sa.String(length=50), nullable=False),
        sa.Column("food_name", sa.String(length=255), nullable=False),
        sa.Column("calories", sa.Float(), nullable=False, server_default="0"),
        sa.Column("protein", sa.Float(), nullable=False, server_default="0"),
        sa.Column(
            "carbohydrates", sa.Float(), nullable=False, server_default="0"
        ),
        sa.Column("fats", sa.Float(), nullable=False, server_default="0"),
        sa.Column("meal_time", sa.Time(), nullable=True),
        sa.Column("date", sa.Date(), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
    )
    op.create_index("ix_diets_id", "diets", ["id"])
    op.create_index("ix_diets_user_id", "diets", ["user_id"])
    op.create_index("ix_diets_meal_type", "diets", ["meal_type"])
    op.create_index("ix_diets_date", "diets", ["date"])

    # ── water_intakes ───────────────────────────────────────
    op.create_table(
        "water_intakes",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("glasses", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "quantity_ml", sa.Integer(), nullable=False, server_default="0"
        ),
        sa.Column("date", sa.Date(), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
    )
    op.create_index("ix_water_intakes_id", "water_intakes", ["id"])
    op.create_index("ix_water_intakes_user_id", "water_intakes", ["user_id"])
    op.create_index("ix_water_intakes_date", "water_intakes", ["date"])

    # ── weight_entries ──────────────────────────────────────
    op.create_table(
        "weight_entries",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("weight", sa.Float(), nullable=False),
        sa.Column("body_fat_percentage", sa.Float(), nullable=True),
        sa.Column("date", sa.Date(), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
    )
    op.create_index("ix_weight_entries_id", "weight_entries", ["id"])
    op.create_index(
        "ix_weight_entries_user_id", "weight_entries", ["user_id"]
    )
    op.create_index("ix_weight_entries_date", "weight_entries", ["date"])


def downgrade() -> None:
    op.drop_table("weight_entries")
    op.drop_table("water_intakes")
    op.drop_table("diets")
    op.drop_table("workouts")
