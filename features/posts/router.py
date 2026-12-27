from fastapi import APIRouter, Depends, HTTPException
from psycopg import Connection

from core.db import get_connection

from features.posts.schemas import (
    PostSummaryResponse,
    PostDetailResponse
)

from features.posts.repository import (
    get_all_published_posts,
    get_published_post_by_slug
)


router = APIRouter()


# Get all published blog posts.
@router.get(
    "/posts",
    response_model=list[PostSummaryResponse]
)
def read_posts(
    connection: Connection = Depends(get_connection)
):

    posts = get_all_published_posts(connection)

    if not posts:
        
        raise HTTPException(
            status_code= 404,
            detail= "No post is publised."
        )
    
    return posts


# Get one published blog post.
@router.get(
    "/posts/{post_slug}",
    response_model=PostDetailResponse
)
def read_post(
    post_slug: str,
    connection: Connection = Depends(get_connection)
):

    post = get_published_post_by_slug(
        connection,
        post_slug
    )

    # Return 404 if the post does not exist or is not published.
    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found."
        )

    return post