from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Item as ItemORM
from app.database import get_db
from app.models import ItemCreate, ItemListResponse, ItemResponse, ItemUpdate
from app.security import get_current_user

router = APIRouter()


def _to_response(item: ItemORM) -> ItemResponse:
    return ItemResponse(id=item.id, name=item.name, price=float(item.price))


# 演示路径参数：FastAPI 将 URL 中的 item_id 解析为 int（公开）
@router.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int, db: AsyncSession = Depends(get_db)):
    db_item = await db.get(ItemORM, item_id)
    if db_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return _to_response(db_item)


# 演示查询参数：分页 skip/limit，并额外返回总数（公开）
@router.get("/items", response_model=ItemListResponse)
async def list_items(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    total = await db.scalar(select(func.count()).select_from(ItemORM))
    result = await db.execute(select(ItemORM).offset(skip).limit(limit))
    return ItemListResponse(
        total=total or 0,
        items=[_to_response(item) for item in result.scalars().all()],
    )


# 演示查询参数：keyword 必填，limit 可选（默认 10）（公开）
@router.get("/search", response_model=list[ItemResponse])
async def search(keyword: str, limit: int = 10, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ItemORM)
        .where(func.lower(ItemORM.name).like(f"%{keyword.lower()}%"))
        .limit(limit)
    )
    return [_to_response(item) for item in result.scalars().all()]


# 演示请求体：需登录后才能创建
@router.post("/items", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(
    item: ItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_item = ItemORM(name=item.name, price=item.price)
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return _to_response(db_item)


# 演示更新：需登录后才能修改，找不到 id 返回 404
@router.put("/items/{item_id}", response_model=ItemResponse)
async def update_item(
    item_id: int,
    item: ItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_item = await db.get(ItemORM, item_id)
    if db_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    db_item.name = item.name
    db_item.price = item.price
    await db.commit()
    await db.refresh(db_item)
    return _to_response(db_item)


# 演示删除：需登录后才能删除，先转成响应模型再删除
@router.delete("/items/{item_id}", response_model=ItemResponse)
async def delete_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_item = await db.get(ItemORM, item_id)
    if db_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    response = _to_response(db_item)
    await db.delete(db_item)
    await db.commit()
    return response
