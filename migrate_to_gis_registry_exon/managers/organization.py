from enum import StrEnum
import httpx

from entity.organization import OrgResponse


class URLs(StrEnum):
    GET_BY_ID = "/api/org-service/organizations/{organization_id}"
    GET_BY_INN = "/api/org-service/organizations/inn/{inn}/kpp"


async def get_org_by_id(client: httpx.AsyncClient, *, organization_id: str):
    organization = await client.get(
        URLs.GET_BY_ID.format(organization_id=organization_id)
    )
    return OrgResponse.model_validate_json(organization.content)


async def get_org_id_by_inn(client: httpx.AsyncClient, *, inn: str) -> str:

    organization = await client.get(URLs.GET_BY_INN.format(inn=inn))
    return organization.content.decode()
