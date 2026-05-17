"""add latitude/longitude and vk_user_id for legacy databases

Revision ID: 20260515_0002
Revises: 20260515_0001
Create Date: 2026-05-15

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260515_0002"
down_revision: Union[str, None] = "20260515_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _column_exists(table: str, column: str) -> bool:
    conn = op.get_bind()
    return (
        conn.execute(
            sa.text(
                "SELECT 1 FROM INFORMATION_SCHEMA.COLUMNS "
                "WHERE TABLE_NAME = :t AND COLUMN_NAME = :c"
            ),
            {"t": table, "c": column},
        ).first()
        is not None
    )


def upgrade() -> None:
    if not _column_exists("spots", "latitude"):
        op.add_column("spots", sa.Column("latitude", sa.Float(), nullable=True))
    if not _column_exists("spots", "longitude"):
        op.add_column("spots", sa.Column("longitude", sa.Float(), nullable=True))
    if not _column_exists("users", "vk_user_id"):
        op.add_column("users", sa.Column("vk_user_id", sa.String(length=32), nullable=True))


def downgrade() -> None:
    if _column_exists("spots", "longitude"):
        op.drop_column("spots", "longitude")
    if _column_exists("spots", "latitude"):
        op.drop_column("spots", "latitude")
    if _column_exists("users", "vk_user_id"):
        op.drop_column("users", "vk_user_id")
