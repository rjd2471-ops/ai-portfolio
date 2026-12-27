from psycopg import Connection
from psycopg.rows import dict_row


# Retrieve skills associated with a published project.
def get_project_skills(connection: Connection, project_slug: str):

    query = """
        SELECT
            s.name,
            s.category,
            s.proficiency
        FROM public.project_skills AS ps

        JOIN public.projects AS p
            ON ps.project_id = p.id

        JOIN public.skills AS s
            ON ps.skill_id = s.id

        WHERE p.slug = %s
        AND p.status = 'published'

        ORDER BY s.display_order ASC, s.name ASC;
    """

    with connection.cursor(row_factory=dict_row) as cursor:

        result = cursor.execute(
            query,
            (project_slug,)
        ).fetchall()

    return result