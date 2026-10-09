"""SalesDoc Django Client Factory.

Django sozlamalari va keshiga avtomatik ulangan SalesDocClient olish.
"""
from typing import Optional
from salesdoc.client import SalesDocClient
from .conf import salesdoc_settings
from .storage import DjangoCacheTokenStorage

_client_instance: Optional[SalesDocClient] = None


def get_salesdoc_client(
    force_new: bool = False,
    dry_run: Optional[bool] = None,
    filial_id: Optional[str] = None,
) -> SalesDocClient:
    """Django sozlamalari asosida to'liq sozlangan SalesDocClient instansiyasini qaytaradi."""
    global _client_instance

    if _client_instance is not None and not force_new and dry_run is None and filial_id is None:
        return _client_instance

    effective_dry_run = dry_run if dry_run is not None else salesdoc_settings.dry_run
    effective_filial = filial_id if filial_id is not None else salesdoc_settings.filial_id

    storage = DjangoCacheTokenStorage(cache_alias=salesdoc_settings.cache_alias)

    client = SalesDocClient(
        base_url=salesdoc_settings.base_url,
        login=salesdoc_settings.login,
        password=salesdoc_settings.password,
        token=salesdoc_settings.token,
        user_id=salesdoc_settings.user_id,
        filial_id=effective_filial,
        token_storage=storage,
        timeout=salesdoc_settings.timeout,
        max_retries=salesdoc_settings.max_retries,
        rate_limit_enabled=salesdoc_settings.rate_limit_enabled,
        dry_run=effective_dry_run,
    )

    if not force_new and dry_run is None and filial_id is None:
        _client_instance = client

    return client
