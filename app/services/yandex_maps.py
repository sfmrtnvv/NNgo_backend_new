"""Yandex Maps: Geocoder, Router v2, Search (организации / места — аналог Places)."""

from __future__ import annotations

from typing import Any, Optional

import httpx

from app.config import Settings, get_settings


class YandexMapsService:
    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._s = settings or get_settings()

    def _key(self) -> str:
        if not self._s.yandex_maps_api_key:
            raise ValueError("YANDEX_MAPS_API_KEY is not set")
        return self._s.yandex_maps_api_key

    async def geocode(self, query: str, *, results: int = 1) -> list[dict[str, Any]]:
        """Адрес/название → координаты (Geocoder HTTP API)."""
        params = {"apikey": self._key(), "geocode": query, "format": "json", "results": str(results)}
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.get(self._s.geocoder_base_url, params=params)
            r.raise_for_status()
            data = r.json()
        out: list[dict[str, Any]] = []
        try:
            members = (
                data.get("response", {})
                .get("GeoObjectCollection", {})
                .get("featureMember", [])
            )
        except AttributeError:
            members = []
        for m in members:
            geo = (m.get("GeoObject") or {})
            name = geo.get("name")
            desc = geo.get("description")
            pos = (
                ((geo.get("Point") or {}).get("pos") or "").split()
            )
            if len(pos) == 2:
                lon, lat = float(pos[0]), float(pos[1])
                out.append({"name": name, "description": desc, "latitude": lat, "longitude": lon})
        return out

    async def route_pedestrian(
        self,
        *,
        waypoints: list[tuple[float, float]],
    ) -> dict[str, Any]:
        """
        Пеший маршрут Router API v2 (GET).
        waypoints: [(lat, lon), ...] минимум 2 точки.
        Формат waypoints: lat1,lon1|lat2,lon2|... см. документацию Yandex Router API.
        """
        if len(waypoints) < 2:
            raise ValueError("At least two waypoints are required")

        wp = "|".join(f"{lat},{lon}" for lat, lon in waypoints)
        params = {"apikey": self._key(), "waypoints": wp, "mode": "walking"}
        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.get(self._s.router_base_url, params=params)
            r.raise_for_status()
            return r.json()

    async def places_search(self, text: str, *, ll: Optional[tuple[float, float]] = None) -> dict[str, Any]:
        """
        Поиск организаций/мест (Search API). Используется как слой «Places» для NNgo.
        ll: (lat, lon) — опционально смещение поиска к центру Нижнего Новгорода.
        """
        params: dict[str, str] = {"apikey": self._key(), "text": text, "type": "biz", "lang": "ru_RU"}
        if ll:
            params["ll"] = f"{ll[1]},{ll[0]}"  # lon,lat
            params["spn"] = "0.05,0.05"
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.get(self._s.search_maps_base_url, params=params)
            r.raise_for_status()
            return r.json()
