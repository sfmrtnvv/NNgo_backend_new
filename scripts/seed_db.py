"""
Запуск сида без Alembic (после создания таблиц):

    python -m scripts.seed_db

Требуется ALEMBIC_DATABASE_URL или DATABASE_URL_SYNC в .env
"""

from __future__ import annotations

import os
import sys

from dotenv import load_dotenv
from sqlalchemy import create_engine

# корень проекта в PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.seed import seed_reference_data  # noqa: E402


def main() -> None:
    load_dotenv()
    url = os.environ.get("ALEMBIC_DATABASE_URL") or os.environ.get("DATABASE_URL_SYNC")
    if not url:
        print("ERROR: set ALEMBIC_DATABASE_URL or DATABASE_URL_SYNC in .env", file=sys.stderr)
        sys.exit(1)

    engine = create_engine(url)
    with engine.begin() as conn:
        stats = seed_reference_data(conn)
    print("Seed completed:", stats)


if __name__ == "__main__":
    main()
