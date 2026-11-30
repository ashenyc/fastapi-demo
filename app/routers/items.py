from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Item as ItemORM
from app.database import get_db, items_db
from app.models import Item, ItemResponse

router = APIRouter()


# 演示路径参数：FastAPI 将 URL 中的 item_id 解析为 int
@router.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int, db: AsyncSession = Depends(get_db)):
    db_item = await db.get(ItemORM, item_id)
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return ItemResponse(id=db_item.id, name=db_item.name, price=float(db_item.price))


# 演示查询参数：keyword 必填，limit 可选（默认 10）
@router.get("/search", response_model=list[ItemResponse])
async def search(keyword: str, limit: int = 10, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ItemORM)
        .where(func.lower(ItemORM.name).like(f"%{keyword.lower()}%"))
        .limit(limit)
    )
    return [
        ItemResponse(id=item.id, name=item.name, price=float(item.price))
        for item in result.scalars().all()
    ]


# 演示请求体：用 Pydantic 模型接收并校验 JSON 数据
@router.post("/items")
async def create_item(item: Item):
    new_id = max(items_db, default=0) + 1
    items_db[new_id] = item.model_dump()
    return {"id": new_id, **item.model_dump()}
