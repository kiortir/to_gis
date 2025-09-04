from enum import StrEnum
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Stands(StrEnum):
    DEV_VIS = "https://dev-vis.aniklab.com/"
    STABLE_VIS = "https://stable-vis.aniklab.com/"
    PROD_VIS = "https://exon.exonproject.ru/"
    PREPROD_VIS = "https://preprod-vis.aniklab.com/"
    STAGE_VIS = "https://stage-vis.aniklab.com/"
    SUID = "https://suid.mos.ru/"
    TEST = "http://localhost/"


class Settings(BaseSettings):

    base_url: Stands

    username: str
    password: str
    
    org_file_path: Path = Path("/resources/orgs.yml")

settings = Settings() # type: ignore
