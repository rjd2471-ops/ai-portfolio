from pydantic import BaseModel


# Defines the structure of project data.
class ProjectResponse(BaseModel):

    title: str
    slug: str
    summary: str | None = None
    description: str | None = None
    github_url: str | None = None
    demo_url: str | None = None
    image_url: str | None = None