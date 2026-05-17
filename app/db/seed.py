"""Идемпотентное заполнение справочников и достопримечательностей."""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.engine import Connection

from app.db.seed_data import (
    APPLICATION_STATUSES,
    BUDGETS_TYPES,
    CATEGORIES,
    COMPANIES_TYPES,
    SPOTS,
    STATUSES_WALK,
)


def _insert_if_empty(conn: Connection, table: str, name_col: str, rows: list[str]) -> int:
    inserted = 0
    for name in rows:
        exists = conn.execute(
            sa.text(f"SELECT 1 FROM {table} WHERE {name_col} = :n"),
            {"n": name},
        ).first()
        if not exists:
            conn.execute(
                sa.text(f"INSERT INTO {table} ({name_col}) VALUES (:n)"),
                {"n": name},
            )
            inserted += 1
    return inserted


def seed_reference_data(conn: Connection) -> dict[str, int]:
    """Заполняет справочники и spots. Возвращает счётчики вставленных строк."""
    stats: dict[str, int] = {}

    stats["companies_types"] = _insert_if_empty(
        conn, "companies_types", "name_company_type", COMPANIES_TYPES
    )
    stats["statuses_walk"] = _insert_if_empty(conn, "statuses_walk", "name_status_walk", STATUSES_WALK)
    stats["application_statuses"] = _insert_if_empty(
        conn, "application_statuses", "name_application_status", APPLICATION_STATUSES
    )

    stats["categories"] = 0
    for name, desc in CATEGORIES:
        if not conn.execute(
            sa.text("SELECT 1 FROM categories WHERE name_category = :n"),
            {"n": name},
        ).first():
            conn.execute(
                sa.text(
                    "INSERT INTO categories (name_category, description_category) VALUES (:n, :d)"
                ),
                {"n": name, "d": desc},
            )
            stats["categories"] += 1

    stats["budgets_types"] = 0
    for name, desc in BUDGETS_TYPES:
        if not conn.execute(
            sa.text("SELECT 1 FROM budgets_types WHERE name_budget_type = :n"),
            {"n": name},
        ).first():
            conn.execute(
                sa.text(
                    "INSERT INTO budgets_types (name_budget_type, description_budget_type) "
                    "VALUES (:n, :d)"
                ),
                {"n": name, "d": desc},
            )
            stats["budgets_types"] += 1

    stats["spots"] = 0
    for name, desc, lat, lon in SPOTS:
        if not conn.execute(
            sa.text("SELECT 1 FROM spots WHERE name_spot = :n"),
            {"n": name},
        ).first():
            conn.execute(
                sa.text(
                    "INSERT INTO spots (name_spot, description_spot, latitude, longitude) "
                    "VALUES (:n, :d, :lat, :lon)"
                ),
                {"n": name, "d": desc, "lat": lat, "lon": lon},
            )
            stats["spots"] += 1

    return stats
