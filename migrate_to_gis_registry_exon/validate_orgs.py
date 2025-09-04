import asyncio
import functools
import logging
from pathlib import Path
import pickle

from _orgs import ORGS
from entity.project import OrganizationRole, ProjectResponse
from main import get_client
from managers import organization, license, project

logger = logging.getLogger("validator")
logger.setLevel(logging.DEBUG)
import sys

handler = logging.StreamHandler(sys.stdout)
handler.setLevel(logging.DEBUG)
logger.addHandler(handler)


def cache_to_disk(fp: Path):

    def decorator(fn):
        nonlocal fp
        foo_fp = fp / str(fn.__name__)

        @functools.wraps(fn)
        async def wrapper(*args, **kwargs):
            nonlocal foo_fp
            local_fp = foo_fp
            if local_fp.exists():
                with local_fp.open("rb") as f:
                    content = pickle.load(f)
                    return content
            content = await fn(*args, **kwargs)
            local_fp.parent.mkdir(parents=True, exist_ok=True)
            with local_fp.open("wb") as f:
                pickle.dump(content, f)
            return content

        return wrapper

    return decorator


# @cache_to_disk(Path("/home/kiortir/dev/migrate_to_gis_registry_exon"))
async def gather_orgs(client, inn_list: list[str]):
    return await asyncio.gather(
        *[organization.get_org_id_by_inn(client, inn=inn) for inn in inn_list]
    )


# @cache_to_disk(Path("/home/kiortir/dev/migrate_to_gis_registry_exon"))
async def gather_clients(client, org_id_list: list[str]):
    return await asyncio.gather(
        *[
            license.get_common_client_by_org_id(
                client, organization_id=org_id
            )
            for org_id in org_id_list
        ]
    )


# @cache_to_disk(Path("/home/kiortir/dev/migrate_to_gis_registry_exon"))
async def gather_projects(client, project_id_list: list[str]):
    logger.debug("Начинаю собирать проекты")
    return [
        p
        for p in await asyncio.gather(
            *[
                project.get_project_by_id(client, project_id=project_id)
                for project_id in project_id_list
            ],
            return_exceptions=True,
        )
        if not isinstance(p, BaseException)
    ]


async def main():
    async with get_client() as client:
        orgs = await gather_orgs(client, [org.inn for org in ORGS])
        print({inn: orgs[index] for index, inn in enumerate([org.inn for org in ORGS])})
        licence_clients = await gather_clients(client, orgs)
        projects_ids = [
            project.projectId
            for lc in licence_clients
            for project in lc.projects
        ]
        projects = await gather_projects(client, projects_ids)
        for project in projects:
            contractor = project.get_member_by_role(
                OrganizationRole.GENERAL_CONTRACTOR
            )
            if not contractor:
                raise ValueError(f"В проекте {project.id} нет генподрядчика")
   
if __name__ == "__main__":
    asyncio.run(main())
