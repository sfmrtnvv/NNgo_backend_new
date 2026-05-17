from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = ""

    jwt_secret_key: str = "dev-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7

    vk_client_id: str = ""
    vk_client_secret: str = ""
    vk_redirect_uri: str = "http://localhost:8000/api/v1/auth/vk/callback"
    vk_token_url: str = "https://id.vk.com/oauth2/token"
    vk_userinfo_url: str = "https://id.vk.com/oauth2/user_info"

    yandex_maps_api_key: str = ""

    yandex_cloud_api_key: str = ""
    yandex_cloud_folder_id: str = ""

    yandex_gpt_completion_url: str = (
        "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    )
    yandex_gpt_model: str = "yandexgpt"  # folder-bound URI built at runtime

    geocoder_base_url: str = "https://geocode-maps.yandex.ru/1.x/"
    router_base_url: str = "https://api.routing.yandex.net/v2/route"
    search_maps_base_url: str = "https://search-maps.yandex.ru/v1/"


@lru_cache
def get_settings() -> Settings:
    return Settings()
