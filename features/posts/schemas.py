from datetime import datetime
from pydantic import BaseModel


# Data returned when displaying the list of blog posts.
class PostSummaryResponse(BaseModel):
    title: str
    slug: str
    summary: str | None = None
    published_at: datetime | None = None


# Data returned when opening an individual blog post.
class PostDetailResponse(BaseModel):
    title: str
    slug: str
    summary: str | None = None
    content: str | None = None
    published_at: datetime | None = None