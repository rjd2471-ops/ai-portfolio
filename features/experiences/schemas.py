from datetime import date
from pydantic import BaseModel


# Defines the structure of experience data.
class ExperienceResponse(BaseModel):

    organization: str
    role: str
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None