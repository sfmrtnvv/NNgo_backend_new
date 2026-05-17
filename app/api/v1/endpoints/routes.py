from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_async_session
from app.models.domain import BudgetType, Category, CompanyType, Spot
from app.schemas.api import RouteGenerateIn, RouteGenerateOut
from app.services.yandex_gpt import YandexGptService

router = APIRouter()


@router.post("/generate", response_model=RouteGenerateOut, summary="Персональный маршрут (YandexGPT)")
async def generate_route(
    body: RouteGenerateIn,
    session: AsyncSession = Depends(get_async_session),
) -> RouteGenerateOut:
    company = await session.get(CompanyType, body.id_company_type)
    if company is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Company type not found")

    budget = await session.get(BudgetType, body.id_budget_type)
    if budget is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Budget type not found")

    category = await session.get(Category, body.id_category)
    if category is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Category not found")

    spots_res = await session.execute(select(Spot).order_by(Spot.id_spot))
    spots = list(spots_res.scalars().all())
    if not spots:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Spots catalog is empty; run migrations")

    catalog = [
        {
            "id_spot": s.id_spot,
            "name": s.name_spot,
            "description": s.description_spot,
            "latitude": s.latitude,
            "longitude": s.longitude,
        }
        for s in spots
    ]

    gpt = YandexGptService()
    try:
        plan = await gpt.generate_route_plan_json(
            company_type_name=company.name_company_type,
            budget_type_name=budget.name_budget_type,
            pace=body.pace,
            category_name=category.name_category,
            spots_catalog=catalog,
        )
    except ValueError as e:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, detail="YandexGPT request failed") from e

    valid_ids = {s.id_spot for s in spots}
    ordered = [i for i in plan.get("ordered_spot_ids", []) if i in valid_ids]
    if len(ordered) < 3:
        ordered = [s.id_spot for s in spots[: min(5, len(spots))]]

    return RouteGenerateOut(
        title=str(plan.get("title", "Прогулка по Нижнему Новгороду")),
        summary=str(plan.get("summary", "")),
        ordered_spot_ids=ordered,
        tips=[str(t) for t in plan.get("tips", [])],
        raw_model=plan,
    )
