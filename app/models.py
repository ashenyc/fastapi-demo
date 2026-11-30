from pydantic import BaseModel


class ItemCreate(BaseModel):
    """创建请求体。"""

    name: str
    price: float


class ItemUpdate(BaseModel):
    """更新请求体。"""

    name: str
    price: float


class ItemResponse(BaseModel):
    """单个 Item 响应模型。"""

    id: int
    name: str
    price: float


class ItemListResponse(BaseModel):
    """列表响应模型，带总数。"""

    total: int
    items: list[ItemResponse]


class UserCreate(BaseModel):
    """注册请求体。"""

    username: str
    password: str


class UserResponse(BaseModel):
    """用户响应模型，不暴露密码。"""

    id: int
    username: str


class Token(BaseModel):
    """登录返回的 JWT。"""

    access_token: str
    token_type: str
