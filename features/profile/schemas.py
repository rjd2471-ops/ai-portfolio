from pydantic import BaseModel


class ProfileResponse(BaseModel):
    name: str
    headline: str | None = None
    bio: str | None = None
    location: str | None = None
    github_url: str | None = None
    linkedin_url: str | None = None
    resume_url: str | None = None
    email: str | None = None