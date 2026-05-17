"""YandexGPT: prompts + Foundation Models completion (async)."""

from __future__ import annotations

import json
import re
from typing import Any, Optional

import httpx

from app.config import Settings, get_settings


def system_prompt_nn_go_assistant() -> str:
    return (
        "Ты — дружелюбный гид по Нижнему Новгороду для приложения NNgo. "
        "Пиши по-русски, кратко и по делу. Не выдумывай факты: если не уверен, скажи об этом. "
        "Учитывай пешие маршруты, ориентиры на набережных, кремле и историческом центре."
    )


def build_route_generation_prompt(
    *,
    company_type_name: str,
    budget_type_name: str,
    pace: str,
    category_name: str,
    spots_catalog: list[dict[str, Any]],
) -> tuple[str, str]:
    """Returns (system, user) messages for personalized route."""
    system = system_prompt_nn_go_assistant()
    catalog_json = json.dumps(spots_catalog, ensure_ascii=False, indent=2)
    user = (
        "Собери персонализированный пеший маршрут по Нижнему Новгороду.\n\n"
        f"Тип компании: {company_type_name}\n"
        f"Бюджет: {budget_type_name}\n"
        f"Темп и тип отдыха: {pace}\n"
        f"Категория интересов: {category_name}\n\n"
        "Доступные точки (выбери только из этого списка по id_spot):\n"
        f"{catalog_json}\n\n"
        "Ответ строго в JSON без markdown, формат:\n"
        '{"title": "...", "summary": "...", "ordered_spot_ids": [1,2,3], "tips": ["..."]}\n'
        "ordered_spot_ids — от 3 до 8 id, логичный порядок прогулки."
    )
    return system, user


def build_spot_proximity_prompt(*, spot_name: str, short_description: str) -> tuple[str, str]:
    """Красивое описание / историческая справка при приближении к точке."""
    system = system_prompt_nn_go_assistant()
    user = (
        f"Пользователь подходит к месту: «{spot_name}». Краткая справка из базы: {short_description}\n\n"
        "Напиши 2–4 абзаца живого текста: что здесь интересного, исторический контекст, "
        "что обратить внимание рядом. Без списка источников."
    )
    return system, user


def _extract_json_object(text: str) -> dict[str, Any]:
    text = text.strip()
    m = re.search(r"\{[\s\S]*\}", text)
    if not m:
        raise ValueError("Model response does not contain JSON object")
    return json.loads(m.group(0))


class YandexGptService:
    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or get_settings()

    def _model_uri(self) -> str:
        fid = self._settings.yandex_cloud_folder_id
        if not fid:
            raise ValueError("YANDEX_CLOUD_FOLDER_ID is not set")
        return f"gpt://{fid}/{self._settings.yandex_gpt_model}/latest"

    async def complete(
        self,
        *,
        system: str,
        user: str,
        temperature: float = 0.3,
        max_tokens: int = 2000,
    ) -> str:
        if not self._settings.yandex_cloud_api_key:
            raise ValueError("YANDEX_CLOUD_API_KEY is not set")

        headers = {
            "Authorization": f"Api-Key {self._settings.yandex_cloud_api_key}",
            "x-folder-id": self._settings.yandex_cloud_folder_id,
            "Content-Type": "application/json",
        }
        body = {
            "modelUri": self._model_uri(),
            "completionOptions": {
                "stream": False,
                "temperature": temperature,
                "maxTokens": max_tokens,
            },
            "messages": [
                {"role": "system", "text": system},
                {"role": "user", "text": user},
            ],
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.post(self._settings.yandex_gpt_completion_url, headers=headers, json=body)
            r.raise_for_status()
            data = r.json()

        alts = data.get("result", {}).get("alternatives") or []
        if not alts:
            raise RuntimeError("Empty YandexGPT response")
        return (alts[0].get("message") or {}).get("text") or ""

    async def generate_route_plan_json(
        self,
        *,
        company_type_name: str,
        budget_type_name: str,
        pace: str,
        category_name: str,
        spots_catalog: list[dict[str, Any]],
    ) -> dict[str, Any]:
        system, user = build_route_generation_prompt(
            company_type_name=company_type_name,
            budget_type_name=budget_type_name,
            pace=pace,
            category_name=category_name,
            spots_catalog=spots_catalog,
        )
        raw = await self.complete(system=system, user=user, temperature=0.35, max_tokens=1500)
        return _extract_json_object(raw)

    async def describe_spot_on_approach(self, *, spot_name: str, short_description: str) -> str:
        system, user = build_spot_proximity_prompt(spot_name=spot_name, short_description=short_description)
        return await self.complete(system=system, user=user, temperature=0.45, max_tokens=1200)
