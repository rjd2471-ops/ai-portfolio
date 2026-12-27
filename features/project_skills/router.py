from fastapi import APIRouter, Depends,HTTPException
from psycopg import Connection

from core.db import get_connection
from features.project_skills.schemas import ProjectSkillResponse
from features.project_skills.repository import get_project_skills


router = APIRouter()


# Return skills associated with a published project.
@router.get(
    "/projects/{project_slug}/skills",
    response_model=list[ProjectSkillResponse]
)
def read_project_skills(
    project_slug: str,
    connection: Connection = Depends(get_connection)
):

    skills = get_project_skills(connection, project_slug)

    if not skills:
        
        raise HTTPException(
            status_code= 404,
            detail= "Not found."
        )
    
    return skills