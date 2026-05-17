from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_async_session
from app.models.domain import Spot
from app.schemas.api import SpotNarrationOut, SpotOut
from app.services.yandex_gpt import YandexGptService

router = APIRouter()


@router.get("", response_model=list[SpotOut], summary="Список достопримечательностей")
async def list_spots(session: AsyncSession = Depends(get_async_session)) -> list[SpotOut]:
    res = await session.execute(select(Spot).order_by(Spot.id_spot))
    return [SpotOut.model_validate(s) for s in res.scalars().all()]


@router.get("/{spot_id}", response_model=SpotOut, summary="Достопримечательность по id")
async def get_spot(
    spot_id: int,
    session: AsyncSession = Depends(get_async_session),
) -> SpotOut:
    spot = await session.get(Spot, spot_id)
    if spot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Spot not found")
    return SpotOut.model_validate(spot)


@router.get(
    "/{spot_id}/narration",
    response_model=SpotNarrationOut,
    summary="Историческая справка при приближении (YandexGPT)",
)
async def spot_narration(
    spot_id: int,
    session: AsyncSession = Depends(get_async_session),
) -> SpotNarrationOut:
    spot = await session.get(Spot, spot_id)
    if spot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Spot not found")
    gpt = YandexGptService()
    try:
        text = await gpt.describe_spot_on_approach(
            spot_name=spot.name_spot,
            short_description=spot.description_spot,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="YandexGPT request failed",
        ) from e
    return SpotNarrationOut(text=text)
