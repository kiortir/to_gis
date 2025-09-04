from enum import StrEnum
import logging
import httpx

from entity.client import (
    AbstractClientCreateRequest,
    AbstractClientResponse,
    ClientCreateRequest,
    Clients,
    AbstractClientRequest,
    CounterpartyCreateRequest,
    GisClientRequest,
    ModuleUpdateRequest,
    VisClientRequest,
)
from .abstract import AbstractManager


class URLs(StrEnum):
    GET_ALL = "/api/license-service/clients"
    GET_COMMON_CLIENT_BY_ORG_ID = (
        "/api/license-service/clients/organizations/{organization_id}"
    )
    GET_GIS_CLIENT_BY_ORG_ID = (
        "/api/license-service/gis-clients/organizations/{organization_id}"
    )
    UPDATE_MODULES = "/api/license-service/modules/modules"
    ADD_NEW_GIS_CLIENT = "/api/license-service/gis-clients/add-new"

    CREATE_GIS_COUNTERPARTY = "/api/license-service/gis-counterparties"

    UPDATE_MODULES_VIS = "/api/license-service/clients/{id}"
    UPDATE_MODULES_GIS = "/api/license-service/gis-clients/{id}"

    CREATE_GIS_CLIENT = "/api/license-service/gis-clients"


async def get_common_client_by_org_id(
    client: httpx.AsyncClient, *, organization_id: str
):
    response = await client.get(
        URLs.GET_COMMON_CLIENT_BY_ORG_ID.format(
            organization_id=organization_id
        )
    )
    response.raise_for_status()
    parsed_response = AbstractClientResponse.model_validate_json(
        response.content
    )
    return parsed_response


async def get_gis_client_by_org_id(
    client: httpx.AsyncClient, *, organization_id: str
):
    response = await client.get(
        URLs.GET_GIS_CLIENT_BY_ORG_ID.format(organization_id=organization_id)
    )
    response.raise_for_status()
    parsed_response = AbstractClientResponse.model_validate_json(
        response.content
    )
    return parsed_response


async def get_common_client_list(client: httpx.AsyncClient):
    response = await client.get(URLs.GET_ALL)
    parsed_response = Clients.model_validate_json(response.content)
    return parsed_response.root


async def set_modules_for_project(
    client: httpx.AsyncClient, *, data: ModuleUpdateRequest
):
    response = await client.put(
        URLs.UPDATE_MODULES, json=data.model_dump(mode="json")
    )
    response.raise_for_status()
    # parsed_response = AbstractClientResponse.model_validate_json(
    #     response.content
    # )
    return True


async def add_new_gis_clients(
    client: httpx.AsyncClient, *, inn_list: list[str]
):
    response = await client.put(URLs.ADD_NEW_GIS_CLIENT, json=inn_list)
    # print(response.headers)
    response.raise_for_status()
    return True


async def create_counterparty(
    client: httpx.AsyncClient,
    *,
    counterparty_request: CounterpartyCreateRequest,
):
    response = await client.post(
        URLs.CREATE_GIS_COUNTERPARTY,
        json=counterparty_request.model_dump(mode="json"),
    )
    response.raise_for_status()
    return True


async def set_gis_modules_for_client(
    client: httpx.AsyncClient,
    *,
    client_id: str,
    client_content: GisClientRequest,
):
    response = await client.put(
        URLs.UPDATE_MODULES_GIS.format(
            id=client_id,
        ),
        json=client_content.model_dump(mode="json"),
    )
    print(response.request.content)
    response.raise_for_status()
    parsed_response = AbstractClientResponse.model_validate_json(
        response.content
    )
    return parsed_response


async def set_vis_modules_for_client(
    client: httpx.AsyncClient,
    *,
    client_id: str,
    client_content: AbstractClientRequest,
):
    response = await client.put(
        URLs.UPDATE_MODULES_VIS.format(
            id=client_id,
        ),
        json=client_content.model_dump(mode="json"),
    )
    response.raise_for_status()
    parsed_response = AbstractClientResponse.model_validate_json(
        response.content
    )
    return parsed_response


async def create_gis_client(
    client: httpx.AsyncClient, *, client_request: AbstractClientCreateRequest
):
    response = await client.post(
        URLs.CREATE_GIS_CLIENT, json=client_request.model_dump(mode="json")
    )
    response.raise_for_status()
    return AbstractClientResponse.model_validate_json(response.content)


class VisClientURLs(StrEnum):
    CREATE = "/api/license-service/clients"
    GET_BY_ORG_ID = (
        "/api/license-service/clients/organizations/{organization_id}"
    )
    UPDATE = "/api/license-service/clients/{id}"
    LIST = "/api/license-service/clients"


class VisLicenseManager(AbstractManager):

    async def create_client(self, *, client: ClientCreateRequest):
        response = await self.client.post(
            VisClientURLs.CREATE, json=client.model_dump(mode="json")
        )
        response.raise_for_status()
        return AbstractClientResponse.model_validate_json(response.content)

    async def get_all(self):
        self.logger.debug(
            f"Собираю информацию по всем клиентам общего реестра"
        )
        response = await self.client.get(URLs.GET_ALL)
        parsed_response = Clients.model_validate_json(response.content)
        return parsed_response.root

    async def get_client(self, *, organization_id: str):
        self.logger.debug(
            f"Собираю информацию по клиенту общего реестра организации {organization_id}"
        )
        url = VisClientURLs.GET_BY_ORG_ID.format(
            organization_id=organization_id
        )
        response = await self.client.get(url)
        response.raise_for_status()
        if not response.content:
            raise httpx.HTTPError("Клиент не найден в реестре ГИС")
        parsed_response = AbstractClientResponse.model_validate_json(
            response.content
        )
        return parsed_response

    async def update(self, *, client_id: str, client: AbstractClientRequest):
        self.logger.debug(
            f"Обновляю информацию по клиенту общего реестра организации {client.organizationOwnerId}"
        )
        url = VisClientURLs.UPDATE.format(
            id=client_id,
        )
        response = await self.client.put(
            url,
            json=client.model_dump(mode="json"),
        )
        response.raise_for_status()
        parsed_response = AbstractClientResponse.model_validate_json(
            response.content
        )
        self.logger.debug(
            f"Информация по клиенту общего реестра организации {client.organizationOwnerId} обновлена"
        )
        return parsed_response


class GisClientURLs(StrEnum):
    # CREATE = "/api/license-service/clients"
    GET_BY_ORG_ID = (
        "/api/license-service/gis-clients/organizations/{organization_id}"
    )
    UPDATE = "/api/license-service/gis-clients/{id}"
    # LIST = "/api/license-service/clients"


class GisLicenseManager(AbstractManager):

    async def get_client(self, *, organization_id: str):
        self.logger.debug(
            f"Собираю информацию по клиенту реестра ГИС организации {organization_id}"
        )
        url = GisClientURLs.GET_BY_ORG_ID.format(
            organization_id=organization_id
        )
        response = await self.client.get(url)
        response.raise_for_status()
        if not response.content:
            raise httpx.HTTPError("Клиент не найден в реестре ГИС")
        parsed_response = AbstractClientResponse.model_validate_json(
            response.content
        )
        return parsed_response

    async def update(self, *, client_id: str, client: AbstractClientRequest):
        self.logger.debug(
            f"Обновляю информацию по клиенту общего реестра организации {client.organizationOwnerId}"
        )
        url = GisClientURLs.UPDATE.format(
            id=client_id,
        )
        response = await self.client.put(
            url,
            json=client.model_dump(mode="json"),
        )
        response.raise_for_status()
        parsed_response = AbstractClientResponse.model_validate_json(
            response.content
        )
        self.logger.debug(
            f"Информация по клиенту общего реестра организации {client.organizationOwnerId} обновлена"
        )
        return parsed_response
