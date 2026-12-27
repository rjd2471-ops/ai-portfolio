from fastapi import APIRouter, Depends,HTTPException
from psycopg import Connection

from core.db import get_connection
from features.projects.schemas import ProjectResponse
from features.projects.repository import get_all_projects


router = APIRouter()


# Return all published projects.
@router.get(
    "/projects",
    response_model=list[ProjectResponse]
)
def read_projects(
    connection: Connection = Depends(get_connection)
):

    projects = get_all_projects(connection)

    if not projects:

        raise HTTPException(
            status_code=404,
            detail= "No Project found."
        )

    return projects