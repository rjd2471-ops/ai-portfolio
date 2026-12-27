from fastapi import APIRouter, Depends, HTTPException
from psycopg import Connection

from core.db import get_connection
from features.profile.repository import get_profile_data
from features.profile.schemas import ProfileResponse


router = APIRouter()


@router.get("/profile", response_model=ProfileResponse)
def read_profile(
    connection: Connection = Depends(get_connection)
):

    profile = get_profile_data(connection)

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    return profile