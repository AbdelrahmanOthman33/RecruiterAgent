from pydantic import BaseModel, ConfigDict


class Social(BaseModel):
    platform: str
    url: str

    model_config = ConfigDict(extra='forbid') 