from pydantic import BaseModel


# Defines the structure of project skill data.
class ProjectSkillResponse(BaseModel):

    name: str
    category: str | None = None
    proficiency: str | None = None