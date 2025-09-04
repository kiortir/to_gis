from enum import StrEnum
import httpx

from entity.project import ProjectResponse


class URLs(StrEnum):
    GET_BY_ID = "/api/project-service"


async def get_project_by_id(client: httpx.AsyncClient, *, project_id: str):
    project = await client.get(URLs.GET_BY_ID, params=dict(id=project_id))
    project.raise_for_status()
    try:
        assert project.json()["code"] == "ERROR"
    except Exception:
        pass
    # print(project_id)
    return ProjectResponse.model_validate_json(project.content)
