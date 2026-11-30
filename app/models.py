from pydantic import BaseModel


class Item(BaseModel):
    """POST 请求体模型。"""

    name: str
    price: float


class ItemResponse(BaseModel):
    """GET 响应模型，与 SQLAlchemy ORM 模型分离。"""

    id: int
    name: str
    price: float
