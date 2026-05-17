from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings

_settings = get_settings()

if not _settings.database_url:
    # Tests / docs can import without DB; real run requires DATABASE_URL
    engine = None
    async_session_maker = None
else:
    engine = create_async_engine(
        _settings.database_url,
        echo=False,
        pool_pre_ping=True,
    )
    async_session_maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    if async_session_maker is None:
        raise RuntimeError("DATABASE_URL is not configured")
    async with async_session_maker() as session:
        yield session
