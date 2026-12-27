from datetime import datetime
from pydantic import BaseModel


# Public information about an uploaded media file.
class MediaResponse(BaseModel):
    file_name: str
    file_type: str | None = None
    file_size: int | None = None
    created_at: datetime | None = None