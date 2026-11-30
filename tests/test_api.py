import pytest
from sqlalchemy import select

from app.database import AsyncSessionLocal, User

USERNAME = "testuser"
PASSWORD = "secret123"


async def register(client, username=USERNAME):
    return await client.post(
        "/users/register", json={"username": username, "password": PASSWORD}
    )


async def login(client, username=USERNAME):
    return await client.post(
        "/token", data={"username": username, "password": PASSWORD}
    )


async def test_register(client):
    response = await register(client)
    assert response.status_code == 201

    body = response.json()
    assert body["username"] == USERNAME
    assert "password" not in body
    assert "hashed_password" not in body

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.username == USERNAME))
        user = result.scalar_one()
        assert user.hashed_password != PASSWORD
        assert user.hashed_password.startswith("$2b$")


async def test_login(client):
    assert (await register(client)).status_code == 201

    response = await login(client)
    assert response.status_code == 200

    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


async def test_create_item(client):
    assert (await register(client)).status_code == 201
    token = (await login(client)).json()["access_token"]

    response = await client.post(
        "/items",
        json={"name": "Apple", "price": 1.5},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201

    body = response.json()
    assert body["id"] > 0
    assert body["name"] == "Apple"
    assert body["price"] == 1.5


async def test_get_missing_item_returns_404(client):
    response = await client.get("/items/999999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Item not found"}


@pytest.mark.parametrize(
    "method, path",
    [("post", "/items"), ("put", "/items/1"), ("delete", "/items/1")],
)
async def test_protected_endpoints_require_auth(client, method, path):
    kwargs = {"json": {"name": "x", "price": 1.0}} if method in {"post", "put"} else {}
    response = await getattr(client, method)(path, **kwargs)
    assert response.status_code == 401
