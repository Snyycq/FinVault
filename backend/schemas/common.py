from pydantic import BaseModel
from typing import Any, Optional, List


class ApiResponse(BaseModel):
    success: bool = True
    message: str = "Success"
    data: Any = None


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    page_size: int
