import urllib.parse

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.security import create_access_token
from app.db.session import get_async_session
from app.models.domain import User
from app.schemas.api import TokenOut, VkCallbackIn

router = APIRouter()


@router.get("/vk/authorize-url", summary="URL для открытия VK ID в WebView / браузере")
async def vk_authorize_url() -> dict[str, str]:
    s = get_settings()
    if not s.vk_client_id or not s.vk_redirect_uri:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="VK OAuth is not configured",
        )
    q = urllib.parse.urlencode(
        {
            "response_type": "code",
            "client_id": s.vk_client_id,
            "redirect_uri": s.vk_redirect_uri,
            "scope": "openid email vkid.personal_info",
        }
    )
    return {"url": f"https://id.vk.com/authorize?{q}"}


@router.get("/vk/callback", summary="OAuth redirect: обмен code → JWT, редирект в приложение")
async def vk_callback_get(
    code: str,
    session: AsyncSession = Depends(get_async_session),
) -> RedirectResponse:
    """Удобно для теста в браузере: редирект с токеном во фрагмент не делаем — возвращаем JSON через POST предпочтительно."""
    token = await _exchange_vk_and_issue_jwt(code, session)
    # Простой редирект на deep link (настройте под клиент)
    return RedirectResponse(url=f"nn-go://auth?access_token={token.access_token}", status_code=302)


@router.post("/vk/token", response_model=TokenOut, summary="Обмен authorization code на JWT NNgo")
async def vk_token(
    body: VkCallbackIn,
    session: AsyncSession = Depends(get_async_session),
) -> TokenOut:
    return await _exchange_vk_and_issue_jwt(body.code, session)


async def _exchange_vk_and_issue_jwt(code: str, session: AsyncSession) -> TokenOut:
    s = get_settings()
    if not s.vk_client_id or not s.vk_client_secret or not s.vk_redirect_uri:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "VK OAuth is not configured")

    form = {
        "grant_type": "authorization_code",
        "code": code,
        "client_id": s.vk_client_id,
        "client_secret": s.vk_client_secret,
        "redirect_uri": s.vk_redirect_uri,
    }
    if s.vk_token_url.endswith("token"):  # optional device_id for mobile
        pass

    async with httpx.AsyncClient(timeout=30.0) as client:
        tr = await client.post(s.vk_token_url, data=form)
        if tr.status_code >= 400:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"VK token error: {tr.text}")
        tokens = tr.json()

    access = tokens.get("access_token")
    if not access:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "VK response has no access_token")

    async with httpx.AsyncClient(timeout=30.0) as client:
        ui = await client.get(
            s.vk_userinfo_url,
            headers={"Authorization": f"Bearer {access}"},
            params={"client_id": s.vk_client_id},
        )
        if ui.status_code >= 400:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"VK user_info error: {ui.text}")
        profile = ui.json()

    user_block = profile.get("user") if isinstance(profile.get("user"), dict) else profile
    vk_id = str(user_block.get("user_id") or user_block.get("id") or user_block.get("sub") or "")
    if not vk_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "VK profile has no user id")

    first = (user_block.get("first_name") or user_block.get("given_name") or "Имя")[:200]
    last = (user_block.get("last_name") or user_block.get("family_name") or "Фамилия")[:200]

    res = await session.execute(select(User).where(User.vk_user_id == vk_id))
    existing = res.scalar_one_or_none()
    if existing:
        existing.name_user = first
        existing.surname_user = last
        await session.commit()
        sub = str(existing.id_user)
    else:
        u = User(surname_user=last, name_user=first, vk_user_id=vk_id)
        session.add(u)
        await session.commit()
        await session.refresh(u)
        sub = str(u.id_user)

    jwt = create_access_token(sub, extra_claims={"vk_user_id": vk_id})
    return TokenOut(access_token=jwt)
