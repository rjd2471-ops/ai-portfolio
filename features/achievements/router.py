from fastapi import APIRouter, Depends,HTTPException
from psycopg import Connection

from core.db import get_connection
from features.achievements.schemas import AchievementResponse
from features.achievements.repository import get_all_achievements


router = APIRouter()


# Return all achievement records.
@router.get(
    "/achievements",
    response_model=list[AchievementResponse]
)
def read_achievements(
    connection: Connection = Depends(get_connection)
):

    achievements = get_all_achievements(connection)

    if not achievements:
        
        raise HTTPException(
            status_code= 404,
            detail= "Achivements not found."
        )
    
    return achievements