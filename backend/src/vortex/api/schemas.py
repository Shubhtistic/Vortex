from __future__ import annotations

from typing import Any

from pydantic import BaseModel


# --- Schema of Global Api Response ---
class ApiResponseSchema(BaseModel):
    """Pydantic schema of global api response"""

    message: str
    status_code: int
    data: Any = None
    meta: dict[str, Any] | None = None
