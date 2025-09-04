from enum import StrEnum
from pydantic import BaseModel


class OrganizationRole(StrEnum):
    INITIATOR = "INITIATOR"
    PROJECT_MANAGER = "PROJECT_MANAGER"
    PROJECT_ADMINISTRATOR = "PROJECT_ADMINISTRATOR"
    CONTROLLER = "CONTROLLER"
    EXECUTOR = "EXECUTOR"
    VIEWER = "VIEWER"
    CUSTOMER = "CUSTOMER"
    TECHNICAL_CUSTOMER_FOR_CW = "TECHNICAL_CUSTOMER_FOR_CW"
    GENERAL_CONTRACTOR = "GENERAL_CONTRACTOR"
    SUBCONTRACTOR = "SUBCONTRACTOR"
    AUTHOR_SUPERVISION = "AUTHOR_SUPERVISION"
    GENERAL_DESIGNER = "GENERAL_DESIGNER"
    TECHNICAL_CUSTOMER = "TECHNICAL_CUSTOMER"
    CONTRACTOR = "CONTRACTOR"
    ANOTHER_PERSON = "ANOTHER_PERSON"
    EXPLOITATION = "EXPLOITATION"


class ProjectParticipantRole(StrEnum):
    PROJECT_MANAGER = "PROJECT_MANAGER"
    PROJECTS_EXECUTOR = "PROJECTS_EXECUTOR"


class UserProjectParticipantRole(BaseModel):
    projectParticipantRole: ProjectParticipantRole


class ProjectOrgUser(BaseModel):
    userId: str
    projectParticipantRole: ProjectParticipantRole


class OrgInProject(BaseModel):
    name: str | None = None
    shortName: str | None = None

    def get_name(self):
        return self.name or self.shortName


class ProjectOrganizationMember(BaseModel):
    id: str
    organizationId: str
    # organization: OrgInProject
    organizationRole: str
    memberUsers: list[ProjectOrgUser]

    def get_user_by_role(
        self,
        participant_role: ProjectParticipantRole | None = None,
    ) -> str | None:
        for user in self.memberUsers:
            if user.projectParticipantRole is participant_role:
                return user.userId


class ProjectResponse(BaseModel):
    id: str
    name: str
    projectOrganizationMembers: list[ProjectOrganizationMember]

    def get_member_by_role(
        self,
        org_role: OrganizationRole,
    ) -> ProjectOrganizationMember | None:
        for member in self.projectOrganizationMembers:
            if member.organizationRole == org_role:
                return member
