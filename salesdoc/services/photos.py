"""SalesDoc Photos Service.

Mahsulot fotosuratlari bilan ishlash servisi (getPhoto, setPhoto).
"""
from typing import Any, Dict, List, Optional
from .base import BaseService


class PhotosService(BaseService):
    """Tovarlar fotosuratlari bilan ishlash servisi."""

    def get_photos(
        self,
        product_id: Optional[str] = None,
        product_code_1c: Optional[str] = None,
        page: int = 1,
        limit: int = 50,
        filial_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Tovar fotosuratlarini olish (getPhoto)."""
        params: Dict[str, Any] = {"page": page, "limit": limit}
        if product_id:
            params["product_id"] = product_id
        if product_code_1c:
            params["product_code_1C"] = product_code_1c

        raw = self._transport.execute(method="getPhoto", params=params, filial_id=filial_id)
        return raw.get("result", {}).get("photos", [])

    def upload_photo(
        self,
        product_id: Optional[str] = None,
        product_code_1c: Optional[str] = None,
        photo_base64: str = "",
        filial_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Tovar fotosuratini Base64 formatida yuklash (setPhoto)."""
        item: Dict[str, Any] = {"photo": photo_base64}
        if product_id:
            item["product_id"] = product_id
        if product_code_1c:
            item["product_code_1C"] = product_code_1c

        return self._post_set(
            method="setPhoto",
            data={"photos": [item]},
            filial_id=filial_id,
        )
