from pydantic import BaseModel


# Defines the structure of education data returned by the API.
class EducationResponse(BaseModel):

    institution: str
    degree: str | None = None
    field: str | None = None
    start_year: int | None = None
    end_year: int | None = None
    description: str | None = None
    score: str | None = None