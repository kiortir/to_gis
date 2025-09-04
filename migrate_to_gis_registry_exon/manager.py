import asyncio
import csv
import logging
from pathlib import Path
from typing import Any

import httpx
from pydantic import BaseModel
from _orgs import OrgInfo

from managers import organization
from managers import license
from managers import project as projectManager


from entity.organization import OrgResponse
from entity.client import (
    AbstractClientRequest,
    AbstractClientResponse,
    ClientCreateRequest,
    CounterpartyCreateRequest,
    GisProject,
    ModuleUpdateContent,
    ModuleUpdateRequest,
    Project,
    GisClientRequest,
    ProjectType,
    VisClientRequest,
    Module,
    VisProject,
    participantCounterparty,
)
from entity.project import (
    ProjectResponse,
    OrganizationRole,
    ProjectParticipantRole,
)
from stats import ProjectInfo


class ExtendedClientProjectInfo(Project, BaseModel):
    contractor_user_id: str
    contractor_org_id: str


class ExtendedClientInfo(AbstractClientResponse, BaseModel):
    projects: list[ExtendedClientProjectInfo]


class OrgContext(BaseModel):
    organization: OrgResponse
    vis_client_data: ExtendedClientInfo


class VisClientDataAggregator:

    def __init__(self, client: httpx.AsyncClient):
        self.client = client
        self.storage: dict[str, AbstractClientResponse] | None = None
        self._dirty = set()

    async def fetch_client_data(self, org_id: str):
        return await license.get_common_client_by_org_id(
            self.client, organization_id=org_id
        )

    async def get_full_data(self):
        clients = await license.get_common_client_list(self.client)
        return {
            client.organizationOwnerId: client
            for client in clients
            if client.organizationOwnerId
        }

    async def get_vis_client(self, org_id: str):
        if self.storage is None:
            self.storage = await self.get_full_data()
        if org_id not in self.storage:
            raise ValueError("Клиент не создан в реесре ВИС")
        # if org_id not in self.storage:
        #     data = await self.fetch_client_data(org_id)
        #     if data:
        #         self.storage[org_id] = data
        return self.storage[org_id]

    async def update_modules(
        self, org_id: str, project_id: str, modules: list[Module]
    ):
        client = await self.get_vis_client(org_id=org_id)
        for project in client.projects:
            if project.projectId == project_id:
                project.modules = modules
                break
        else:
            raise ValueError(
                f"Для контрагента {org_id} не создался проект {project_id}"
            )
        self._dirty.add(org_id)


# class MigrationManager:

#     def __init__(
#         self, client: httpx.AsyncClient, orgs: list[OrgInfo]
#     ) -> None:
#         self.orgs = orgs
#         self.client: httpx.AsyncClient = client
#         self.context: dict[str, OrgContext] = dict()
#         self.vis_data_manager = VisClientDataAggregator(client=self.client)
#         self.orgs_not_existing_in_license_service = []

#     async def get_org(self, original_org_data: OrgInfo):
#         org_id = await organization.get_org_id_by_inn(
#             self.client, inn=original_org_data.inn
#         )
#         org_data = await organization.get_org_by_id(
#             self.client, organization_id=org_id
#         )
#         assert org_data == original_org_data
#         return org_data

#     async def get_org_as_vis_client(self, original_org_data: OrgInfo):
#         org_id = await organization.get_org_id_by_inn(
#             self.client, inn=original_org_data.inn
#         )
#         org_data = await organization.get_org_by_id(
#             self.client, organization_id=org_id
#         )
#         assert org_data == original_org_data
#         return org_data

#     async def fetch_project_data(self, project_to_fetch: Project):
#         project_data = await projectManager.get_project_by_id(
#             self.client, project_id=project_to_fetch.projectId
#         )
#         contractor = project_data.get_member_by_role(
#             OrganizationRole.GENERAL_CONTRACTOR
#         )
#         if contractor is None:
#             raise ValueError(f"В проекте {project_data.id} нет генподрядчика")
#         # user_id = contractor.get_user_by_role(
#         #     ProjectParticipantRole.PROJECT_MANAGER
#         # )
#         if not contractor.memberUsers:
#             raise ValueError(
#                 f"В проекте {project_data.id} нет руководителя генподрядчика"
#             )
#         user_id = contractor.memberUsers[0].userId
#         return ExtendedClientProjectInfo(
#             projectId=project_data.id,
#             modules=project_to_fetch.modules,
#             contractor_org_id=contractor.organizationId,
#             contractor_user_id=user_id,
#         )

#     async def preprocess(self):
#         for org in self.orgs:
#             org_data = await self.get_org(org)
#             vis_client_data = await license.get_common_client_by_org_id(
#                 self.client, organization_id=org_data.id
#             )
#             if not vis_client_data:
#                 continue
#             extended_project_data = await asyncio.gather(
#                 *[
#                     self.fetch_project_data(project)
#                     for project in vis_client_data.projects
#                 ]
#             )
#             extended_vis_client_data = ExtendedClientInfo(
#                 id=vis_client_data.id,
#                 organizationOwnerId=vis_client_data.organizationOwnerId,
#                 projects=extended_project_data,
#             )
#             self.context[org_data.id] = OrgContext(
#                 organization=org_data,
#                 vis_client_data=extended_vis_client_data,
#             )

#     async def update_modules_and_set_counterparties(self):
#         for context in self.context.values():
#             gis_client = await license.get_gis_client_by_org_id(
#                 self.client, organization_id=context.organization.id
#             )
#             for project in context.vis_client_data.projects:
#                 await license.create_counterparty(
#                     self.client,
#                     counterparty_request=CounterpartyCreateRequest(
#                         organizationOwnerId=context.vis_client_data.organizationOwnerId,  # type: ignore
#                         projectId=project.projectId,
#                         participantCounterparty=participantCounterparty(
#                             userId=project.contractor_user_id,
#                             organizationId=project.contractor_org_id,
#                         ),
#                     ),
#                 )
#             for project in context.vis_client_data.projects:
#                 await self.vis_data_manager.update_modules(
#                     org_id=project.contractor_org_id,
#                     project_id=project.projectId,
#                     modules=project.modules,
#                 )
#             gis_request = GisClientRequest(
#                 id=gis_client.id,
#                 organizationOwnerId=context.organization.id,
#                 projects=[
#                     Project.model_validate(project.model_dump())
#                     for project in context.vis_client_data.projects
#                 ],
#             )
#             await license.set_gis_modules_for_client(
#                 self.client,
#                 client_id=gis_client.id,
#                 client_content=gis_request,
#             )

#             # vis_client_data = license.get_common_client_by_org_id(self.client, organization_id=context.vis_client_data.)
#             # await license.set_modules_for_client(
#             #     self.client,
#             # )

#     async def migrate(self):
#         await self.preprocess()
#         await license.add_new_gis_clients(
#             self.client, inn_list=[org.inn for org in self.orgs]
#         )

#         await self.update_modules_and_set_counterparties()

#         if self.vis_data_manager.storage is None:
#             raise ValueError()
#         for vis_counterparty in self.vis_data_manager.storage.values():
#             await license.set_vis_modules_for_client(
#                 self.client,
#                 client_id=vis_counterparty.id,
#                 client_content=AbstractClientRequest(
#                     id=vis_counterparty.id,
#                     organizationOwnerId=vis_counterparty.organizationOwnerId,
#                     projects=vis_counterparty.projects,
#                     # projectType=ProjectType.G,
#                 ),
#             )


class ExistsInGISRegistryError(BaseException): ...


# class VisClientAggregator2:

#     def __init__(self, client: httpx.AsyncClient):
#         self.client = client
#         self.data: dict[str, VisClientRequest] | None = None
#         self._dirty = {}

#     async def get_storage(self):
#         if self.data is None:
#             self.data = {
#                 c.id: VisClientRequest(
#                     id=c.id,
#                     organizationOwnerId=c.organizationOwnerId,
#                     projects=c.projects,
#                 )
#                 for c in await license.get_common_client_list(self.client)
#             }
#         return self.data

#     async def add_project_data_for_another_vis_client(
#         self, org_id: str, project: Project
#     ):
#         storage = await self.get_storage()
#         vis_client = storage[org_id]
#         vis_client.projects.append(pro)

import sys
import datetime

migration_logger = logging.getLogger("migration")
migration_logger.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
stdout_handler = logging.StreamHandler(sys.stdout)
stdout_handler.setLevel(logging.DEBUG)
stdout_handler.setFormatter(formatter)

file_handler = logging.FileHandler(
    f"/logs/logs_{datetime.datetime.now().timestamp()}.log"
)
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)


migration_logger.addHandler(file_handler)
migration_logger.addHandler(stdout_handler)


class MigrationManager2:

    def __init__(self, client: httpx.AsyncClient) -> None:
        self.client: httpx.AsyncClient = client

    async def get_org_as_common_registry_client(self, org_id: str):
        vis_license_manager = license.VisLicenseManager(self.client)
        try:
            org_as_vis_client = await vis_license_manager.get_client(
                organization_id=org_id
            )
        except httpx.HTTPError:
            try:
                gis_license_manager = license.GisLicenseManager(self.client)
                if await gis_license_manager.get_client(
                    organization_id=org_id
                ):
                    migration_logger.error(
                        f"Организация {org_id} уже есть в реестре ГИС"
                    )
                    raise ExistsInGISRegistryError(
                        f"Организация {org_id} уже есть в реестре ГИС"
                    )
            except httpx.HTTPError:
                pass
            client_content = ClientCreateRequest(
                organizationOwnerId=org_id, projects=[]
            )
            org_as_vis_client = await vis_license_manager.create_client(
                client=client_content
            )
        return org_as_vis_client

    async def migrate(self, org_inn: str):
        gis_license_manager = license.GisLicenseManager(self.client)
        vis_license_manager = license.VisLicenseManager(self.client)

        migration_logger.info(
            f"Собираем информацию об организации инн {org_inn}"
        )
        org_id = await organization.get_org_id_by_inn(
            self.client, inn=org_inn
        )
        gis_org_data = await organization.get_org_by_id(
            self.client, organization_id=org_id
        )

        # org_as_vis_client = await license.get_common_client_by_org_id(
        #     self.client, organization_id=org_id
        # )
        org_as_vis_client = await self.get_org_as_common_registry_client(
            org_id
        )
        migration_logger.info(
            f"Клиент ВИС для организации: {org_as_vis_client.organizationOwnerId}"
        )
        project_ids = [p.projectId for p in org_as_vis_client.projects]
        projects = await asyncio.gather(
            *[
                projectManager.get_project_by_id(self.client, project_id=p_id)
                for p_id in project_ids
            ],
            return_exceptions=True,
        )
        project_without_error = [
            project
            for project in projects
            if not isinstance(project, httpx.HTTPStatusError)
        ]
        for project in project_without_error:
            if isinstance(project, BaseException):
                raise project
            # general_contractor = project.get_member_by_role(
            #     OrganizationRole.GENERAL_CONTRACTOR
            # )
            # if not general_contractor:
            #     # raise ValueError(
            #     #     f"В проекте {project.id} нет генерального подрядчика"
            #     # )
            #     migration_logger.info(f"В проекте {project.id} нет генерального подрядчика")
            #     continue
            # if not general_contractor.memberUsers:
            #     # raise ValueError(
            #     #     f"В проекте {project.id} нет сотрудников генерального подрядчика"
            #     # )
            #     migration_logger.info(
            #         f"В проекте {project.id} нет сотрудников генерального подрядчика"
            #     )
            #     continue
        # customer = project.get_member_by_role(OrganizationRole.CUSTOMER)
        migration_logger.info(f"Проекты собраны")
        await license.add_new_gis_clients(self.client, inn_list=[org_inn])
        org_as_gis_client = await license.get_gis_client_by_org_id(
            self.client, organization_id=org_id
        )
        module_map = {
            p.projectId: p.modules for p in org_as_vis_client.projects
        }
        projectStats: list[ProjectInfo] = []
        projects_with_counterparties_data = []

        for project in project_without_error:
            if isinstance(project, BaseException):
                raise project
            projectInfo = ProjectInfo(
                base_url=str(self.client.base_url),
                gis_org_inn=gis_org_data.inn,
                gis_org_id=gis_org_data.id,
                gis_org_name=gis_org_data.shortName or gis_org_data.name,
                project_id=project.id,
                project_name=project.name,
            )
            projectStats.append(projectInfo)
            general_contractor = project.get_member_by_role(
                OrganizationRole.GENERAL_CONTRACTOR
            )
            if not general_contractor:
                # raise ValueError(
                #     f"В проекте {project.id} нет генерального подрядчика"
                # )
                migration_logger.error(
                    f"В проекте {project.id} нет генерального подрядчика"
                )
                continue
            if general_contractor.organizationId == org_id:
                migration_logger.error(
                    f"В проекте {project.id} совпадает инициатор и генподрядчик; контрагент не будет установлен"
                )
                continue

            if not general_contractor.memberUsers:
                # raise ValueError(
                #     f"В проекте {project.id} нет сотрудников генерального подрядчика"
                # )
                migration_logger.error(
                    f"В проекте {project.id} нет сотрудников генерального подрядчика"
                )
                continue
            member = general_contractor.memberUsers[0]

            project_modules = module_map[project.id]
            await license.create_counterparty(
                self.client,
                counterparty_request=CounterpartyCreateRequest(
                    organizationOwnerId=org_id,
                    projectId=project.id,
                    participantCounterparty=participantCounterparty(
                        userId=member.userId,
                        organizationId=general_contractor.organizationId,
                    ),
                ),
            )
            migration_logger.info(
                f"Проекту {project.id} проставлен контрагент"
            )
            contractor_org_data = await organization.get_org_by_id(
                self.client, organization_id=general_contractor.organizationId
            )
            projectInfo.vis_org_id = general_contractor.organizationId
            projectInfo.vis_org_name = (
                contractor_org_data.name or contractor_org_data.shortName
            )
            projects_with_counterparties_data.append(
                (
                    project.id,
                    general_contractor.organizationId,
                    project_modules,
                )
            )

        aggregator = VisClientDataAggregator(self.client)
        for project in projects_with_counterparties_data:
            project_id, vis_client_org, modules = project

            await aggregator.update_modules(
                vis_client_org, project_id, modules
            )

        migration_logger.info(f"Вис-клиентам запомнены модули")
        for dirty_org_id in list(aggregator._dirty):
            client_data = await aggregator.get_vis_client(dirty_org_id)
            client_content = AbstractClientRequest(
                id=client_data.id,
                organizationOwnerId=client_data.organizationOwnerId,
                projects=[
                    Project(
                        projectId=p.projectId,
                        projectStatus=p.projectStatus,
                        modules=p.modules,
                        projectType=ProjectType.GIS_PROJECT,
                    )
                    for p in client_data.projects
                ],
            )
            await vis_license_manager.update(
                client_id=client_data.id,
                client=client_content,
            )
        await gis_license_manager.update(
            client_id=org_as_gis_client.id,
            client=AbstractClientRequest(
                id=org_as_gis_client.id,
                organizationOwnerId=org_as_gis_client.organizationOwnerId,
                projects=[
                    Project(
                        projectId=p.projectId,
                        projectStatus=p.projectStatus,
                        modules=p.modules,
                        projectType=ProjectType.GIS_PROJECT,
                    )
                    for p in org_as_vis_client.projects
                ],
            ),
        )
        migration_logger.info(
            f"Организации {org_id} в реестре ГИС обновлены модули"
        )
        statsPath = Path("stats.csv")
        statsPath.touch(exist_ok=True)
        with statsPath.open("a", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "gis_org_id",
                    "gis_org_inn",
                    "gis_org_name",
                    "project_gis_url",
                    "project_id",
                    "project_name",
                    "project_url",
                    "vis_org_id",
                    "vis_org_name",
                    "project_vis_url",
                ],
                delimiter=";",
            )
            # writer.writeheader()
            writer.writerows(
                [project.model_dump(mode="json") for project in projectStats]
            )
