from pydantic import BaseModel, Field, computed_field


class ProjectInfo(BaseModel):
    base_url: str = Field(exclude=True)
    
    gis_org_id: str
    gis_org_inn: str
    gis_org_name: str

    project_id: str
    project_name: str

    vis_org_id: str | None = None
    vis_org_name: str | None = None

    @computed_field
    @property
    def project_url(self) -> str:
        return f"{self.base_url.rstrip("/")}/projects/{self.project_id}/"

    @computed_field
    @property
    def project_vis_url(self) -> str | None:
        if self.vis_org_id is None:
            return None
        return f"{self.base_url.rstrip("/")}/management/organizations/{self.vis_org_id}/project/{self.project_id}/"

    @computed_field
    @property
    def project_gis_url(self) -> str:
        return f"{self.base_url.rstrip("/")}/management/organizations/{self.gis_org_id}/gis-project/{self.project_id}/"
