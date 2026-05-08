from pydantic import BaseModel


class CategoryCreate(BaseModel):
    code: str
    name: str
    type: str  # income or expense
    sort_order: int = 0


class CategoryUpdate(BaseModel):
    name: str | None = None
    sort_order: int | None = None
    is_active: bool | None = None


class CategoryResponse(BaseModel):
    id: int
    code: str
    name: str
    type: str
    sort_order: int
    is_active: bool

    model_config = {"from_attributes": True}
