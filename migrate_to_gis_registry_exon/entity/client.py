import datetime
from enum import StrEnum
from pydantic import BaseModel, Field, RootModel


class ProjectType(StrEnum):
    GIS_PROJECT = "GIS_PROJECT"
    VIS_PROJECT = "INDIVIDUAL_PROJECT"


class Module(BaseModel):
    isActive: bool
    moduleType: str
    status: str
    expiration: datetime.datetime | None = None
    dayDelay: int
    notificationTimer: int
    notes: str | None = None


class Project(BaseModel):
    projectId: str
    projectStatus: str = "ACTIVE"
    modules: list[Module]
    projectType: ProjectType | None = ProjectType.GIS_PROJECT


class VisProject(Project, BaseModel):
    projectId: str
    projectStatus: str = "ACTIVE"
    modules: list[Module]

    # projectName: str
    # contractorHierarchyPointType: str
    projectType: ProjectType = ProjectType.VIS_PROJECT


class GisProject(Project, BaseModel):
    projectId: str
    projectStatus: str = "ACTIVE"
    modules: list[Module]

    # projectName: str
    # contractorHierarchyPointType: str
    projectType: ProjectType = ProjectType.GIS_PROJECT


class AbstractClientResponse(BaseModel):
    # organizationOwnerName: str
    id: str
    organizationOwnerId: str | None
    organizationOwnerName: str | None
    projects: list[Project]


class ClientResponse(AbstractClientResponse, BaseModel):
    id: str


Clients = RootModel[list[AbstractClientResponse]]


class AbstractClientRequest(BaseModel):
    # projectType: ProjectType
    id: str
    organizationOwnerId: str | None
    # organizationOwnerName: str
    projects: list[Project]


class GisClientRequest(AbstractClientRequest, BaseModel):
    # projectType: ProjectType = ProjectType.GIS_PROJECT
    ...


class VisClientRequest(AbstractClientRequest, BaseModel):
    # projectType: ProjectType = ProjectType.VIS_PROJECT
    ...


class participantCounterparty(BaseModel):
    userId: str
    organizationId: str


class CounterpartyCreateRequest(BaseModel):
    organizationOwnerId: str
    projectId: str
    participantCounterparty: participantCounterparty


class ModuleUpdateContent(BaseModel):
    isActive: bool
    moduleType: str


class ModuleUpdateRequest(BaseModel):
    organizationOwnerId: str
    projectId: str
    projectType: ProjectType
    modules: list[ModuleUpdateContent]


class AbstractClientCreateRequest(BaseModel):
    organizationOwnerId: str
    projects: list[Project]


class ClientCreateRequest(BaseModel):
    organizationOwnerId: str
    projects: list[Project] = Field(default_factory=list)
