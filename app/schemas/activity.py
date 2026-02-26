from pydantic import BaseModel, ConfigDict, Field


class ActivityOut(BaseModel):
    id: int
    name: str
    level: int
    parent_id: int | None

    model_config = ConfigDict(from_attributes=True)


class ActivityTreeOut(ActivityOut):
    children: list["ActivityTreeOut"] = Field(default_factory=list)


ActivityTreeOut.model_rebuild()
