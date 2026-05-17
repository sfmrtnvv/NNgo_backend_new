from fastapi import APIRouter

from app.api.v1.endpoints import auth as auth_ep
from app.api.v1.endpoints import routes as routes_ep
from app.api.v1.endpoints import spots as spots_ep

api_router = APIRouter()
api_router.include_router(auth_ep.router, prefix="/auth", tags=["auth"])
api_router.include_router(spots_ep.router, prefix="/spots", tags=["spots"])
api_router.include_router(routes_ep.router, prefix="/routes", tags=["routes"])