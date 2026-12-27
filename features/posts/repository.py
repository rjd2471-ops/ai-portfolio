from psycopg import Connection
from psycopg.rows import dict_row


# Get all published blog posts.
def get_all_published_posts(connection: Connection):

    query = """
        SELECT
            title,
            slug,
            summary,
            published_at
        FROM public.posts
        WHERE status = 'published'
        ORDER BY published_at DESC NULLS LAST;
    """

    with connection.cursor(row_factory=dict_row) as cursor:
        result = cursor.execute(query).fetchall()

    return result


# Get one published blog post using its slug.
def get_published_post_by_slug(
    connection: Connection,
    post_slug: str
):

    query = """
        SELECT
            title,
            slug,
            summary,
            content,
            published_at
        FROM public.posts
        WHERE slug = %s
        AND status = 'published';
    """

    with connection.cursor(row_factory=dict_row) as cursor:
        result = cursor.execute(
            query,
            (post_slug,)
        ).fetchone()

    return result