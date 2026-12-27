from pydantic import BaseModel


# Defines the structure of skill data.
class SkillResponse(BaseModel):

    name: str
    category: str | None = None
    proficiency: str | None = None
    display_order: int | None = None