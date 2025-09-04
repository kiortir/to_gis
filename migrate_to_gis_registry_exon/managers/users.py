from enum import StrEnum
import httpx


class URLs(StrEnum):
    CURRENT = "/api/users-service/users/current"


async def get_current_user(client: httpx.AsyncClient):
    user = await client.get(URLs.CURRENT)
    return user.json()
