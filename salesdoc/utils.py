"""SalesDoc SDK Utilities.

Yordamchi funksiyalar: xavfsiz loglash, ma'lumotlarni bo'laklash (chunking) va sanalarni formatlash.
"""
from typing import Any, Dict, Generator, List, Sequence, TypeVar

T = TypeVar("T")

# SalesDoc SET metodlari bitta so'rovda ko'pi bilan 250 ta element qabul qiladi
SALESDOC_DEFAULT_BATCH_LIMIT = 250

SENSITIVE_KEYS = {"password", "token", "secret", "auth", "key"}


def chunk_list(items: Sequence[T], chunk_size: int = SALESDOC_DEFAULT_BATCH_LIMIT) -> Generator[List[T], None, None]:
    """Ro'yxatni berilgan chunk_size bo'yicha bo'laklarga (partiyalarga) ajratib beruvchi generator."""
    if chunk_size <= 0:
        raise ValueError("chunk_size musbat son bo'lishi shart")
    for i in range(0, len(items), chunk_size):
        yield list(items[i : i + chunk_size])


def mask_string(val: str, show_chars: int = 4) -> str:
    """Maxfiy satrlarni niqoblash (masalan 'abc123xyz' -> 'abc1***xyz')."""
    if not val:
        return ""
    if len(val) <= show_chars * 2:
        return "********"
    return f"{val[:show_chars]}...{val[-show_chars:]}"


def sanitize_for_logging(data: Any) -> Any:
    """Loglarga chiqarishdan oldin token va parollarni xavfsiz niqoblaydi."""
    if isinstance(data, dict):
        sanitized: Dict[str, Any] = {}
        for k, v in data.items():
            if any(s in k.lower() for s in SENSITIVE_KEYS):
                if isinstance(v, str):
                    sanitized[k] = mask_string(v)
                elif isinstance(v, dict):
                    sanitized[k] = sanitize_for_logging(v)
                else:
                    sanitized[k] = "********"
            else:
                sanitized[k] = sanitize_for_logging(v)
        return sanitized
    elif isinstance(data, list):
        return [sanitize_for_logging(item) for item in data]
    return data
