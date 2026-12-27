from datetime import date as Date
from pydantic import BaseModel


# Defines the structure of achievement data.
class AchievementResponse(BaseModel):

    title: str
    description: str | None = None
    date: Date | None = None
    credential_url: str | None = None