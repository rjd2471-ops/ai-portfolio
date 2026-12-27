from fastapi import Depends,HTTPException,APIRouter
from features.education.schemas import EducationResponse
from psycopg import Connection
from core.db import get_connection
from features.education.repository import get_all_education

router = APIRouter()

@router.get("/education",response_model= list[EducationResponse])
def read_education(
    connection:Connection = Depends(get_connection)
):
    education = get_all_education(connection)

    if not education:
        raise HTTPException(
            status_code= 404,
            detail="Education detail not found."
        )

    return education