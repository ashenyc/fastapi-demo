from collections.abc import AsyncGenerator
from decimal import Decimal

from sqlalchemy import Numeric, String, func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

DATABASE_URL = "mysql+aiomysql://root:mysql@localhost:3306/fastapi_demo_db"

engine = create_async_engine(DATABASE_URL)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Item(Base):
    """SQLAlchemy ORM 模型，对应数据库表 items。"""

    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        count = await session.scalar(select(func.count()).select_from(Item))
        if count == 0:
            session.add_all(
                [
                    Item(name="Apple", price=Decimal("5.5")),
                    Item(name="Banana", price=Decimal("2.0")),
                ]
            )
            await session.commit()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


# POST 接口暂未接入数据库，继续用内存字典模拟
items_db: dict[int, dict] = {
    1: {"name": "Apple", "price": 5.5},
    2: {"name": "Banana", "price": 2.0},
}
