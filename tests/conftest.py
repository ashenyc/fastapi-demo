import os

import pymysql

TEST_DATABASE_URL = "mysql+aiomysql://root:mysql@localhost:3306/fastapi_demo_test_db"
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

_connection = pymysql.connect(
    host="localhost", user="root", password="mysql", charset="utf8mb4"
)
try:
    with _connection.cursor() as cursor:
        cursor.execute("CREATE DATABASE IF NOT EXISTS fastapi_demo_test_db")
    _connection.commit()
finally:
    _connection.close()

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

import app.database as database
from app.main import app

database.engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
database.AsyncSessionLocal = async_sessionmaker(
    database.engine, expire_on_commit=False
)


@pytest_asyncio.fixture
async def client():
    async with database.engine.begin() as conn:
        await conn.run_sync(database.Base.metadata.drop_all)
        await conn.run_sync(database.Base.metadata.create_all)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
