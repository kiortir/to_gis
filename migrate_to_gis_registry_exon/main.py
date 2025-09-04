import asyncio
from contextlib import asynccontextmanager
from enum import StrEnum

import httpx

from auth.direct import ExonDirectAuth


from _orgs import ORGS
from manager import (
    ExistsInGISRegistryError,
    MigrationManager2,
)


from settings import settings


@asynccontextmanager
async def get_client():
    auth = ExonDirectAuth(
        username=settings.username,
        password=settings.password,
        client_id="ExonReactApp",
        realm="SpringBoot",
    )
    timeout = httpx.Timeout(60.0, read=None)
    client = httpx.AsyncClient(
        base_url=settings.base_url, auth=auth, timeout=timeout
    )

    yield client
    await client.aclose()


async def main():
    async with get_client() as client:
        manager = MigrationManager2(client)
        for org in ORGS:
            try:
                await manager.migrate(org.inn)
            except ExistsInGISRegistryError:
                pass


if __name__ == "__main__":
    asyncio.run(main())
