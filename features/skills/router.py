from fastapi import APIRouter, Depends,HTTPException
from psycopg import Connection

from core.db import get_connection
from features.skills.schemas import SkillResponse
from features.skills.repository import get_all_skills


router = APIRouter()


# Return all skills.
@router.get(
    "/skills",
    response_model=list[SkillResponse]
)
def read_skills(
    connection: Connection = Depends(get_connection)
):

    skills = get_all_skills(connection)

    if not skills:
        
        raise HTTPException(
            status_code= 404,
            detail="Skills not found.")
    
    return skills