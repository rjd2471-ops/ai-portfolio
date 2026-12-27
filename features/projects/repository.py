from psycopg import Connection
from psycopg.rows import dict_row


# Retrieve all published projects from the database.
def get_all_projects(connection: Connection):

    query = """
        SELECT
            title,
            slug,
            summary,
            description,
            github_url,
            demo_url,
            image_url
        FROM public.projects
        WHERE status = 'published'
        ORDER BY created_at DESC;
    """

    with connection.cursor(row_factory=dict_row) as cursor:

        result = cursor.execute(query).fetchall()

    return result