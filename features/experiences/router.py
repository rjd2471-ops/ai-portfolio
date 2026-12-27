from fastapi import Depends,HTTPException,APIRouter
from features.experiences.schemas import ExperienceResponse
from psycopg import Connection
from core.db import get_connection 
from features.experiences.repository import get_all_experiences


router = APIRouter()

# Return all experience records.
@router.get(
    "/experiences",
    response_model=list[ExperienceResponse]
)
def read_experiences(connection : Connection = Depends(get_connection)):

    experiences = get_all_experiences(connection)

    if not experiences:
        raise HTTPException(
            status_code=404,
            detail="Experience have no data."
        )

    return experiences          