from fastapi import APIRouter, Depends,HTTPException
from psycopg import Connection

from core.db import get_connection

from features.media.schemas import MediaResponse
from features.media.repository import get_all_media


router = APIRouter()


# Get all media metadata.
@router.get(
    "/media",
    response_model=list[MediaResponse]
)
def read_media(
    connection: Connection = Depends(get_connection)
):

    media = get_all_media(connection)

    if not media:
        raise HTTPException(
            status_code= 404,
            detail="Currently no media found."
        )

    return media