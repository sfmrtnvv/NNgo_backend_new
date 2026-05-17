"""seed reference data and 15 Nizhny Novgorod spots

Revision ID: 20260515_0003
Revises: 20260515_0002
Create Date: 2026-05-15

"""

from typing import Sequence, Union

from alembic import op

revision: str = "20260515_0003"
down_revision: Union[str, None] = "20260515_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    from app.db.seed import seed_reference_data

    seed_reference_data(op.get_bind())


def downgrade() -> None:
    from app.db.seed_data import BUDGETS_TYPES, CATEGORIES, SPOTS

    import sqlalchemy as sa

    conn = op.get_bind()
    for name, _, _, _ in SPOTS:
        conn.execute(sa.text("DELETE FROM spots WHERE name_spot = :n"), {"n": name})
    for name, _ in BUDGETS_TYPES:
        conn.execute(sa.text("DELETE FROM budgets_types WHERE name_budget_type = :n"), {"n": name})
    for name, _ in CATEGORIES:
        conn.execute(sa.text("DELETE FROM categories WHERE name_category = :n"), {"n": name})
