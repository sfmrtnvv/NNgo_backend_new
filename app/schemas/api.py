from typing import Optional

from pydantic import BaseModel, Field


class SpotOut(BaseModel):
    id_spot: int
    name_spot: str
    description_spot: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    model_config = {"from_attributes": True}


class GeocodeIn(BaseModel):
    query: str = Field(..., min_length=2, max_length=500)
    results: int = Field(3, ge=1, le=10)


class RoutePedestrianIn(BaseModel):
    waypoints: list[tuple[float, float]] = Field(..., min_length=2, max_length=25)


class PlacesSearchIn(BaseModel):
    text: str = Field(..., min_length=2, max_length=300)
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class RouteGenerateIn(BaseModel):
    id_company_type: int
    id_budget_type: int
    pace: str = Field(..., description="Например: «активный» или «спокойный»")
    id_category: int


class RouteGenerateOut(BaseModel):
    title: str
    summary: str
    ordered_spot_ids: list[int]
    tips: list[str]
    raw_model: Optional[dict] = None


class SpotNarrationIn(BaseModel):
    id_spot: int


class SpotNarrationOut(BaseModel):
    text: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class VkCallbackIn(BaseModel):
    code: str
    state: Optional[str] = None
    device_id: Optional[str] = None
