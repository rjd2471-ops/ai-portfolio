from psycopg import Connection
from psycopg.rows import dict_row

def get_profile_data(connection: Connection):

    query = """
        SELECT
            name,
            headline,
            bio,
            email,
            location,
            github_url,
            linkedin_url,
            resume_url
        FROM public.profile
        WHERE id = 1;
    """

    with connection.cursor(row_factory=dict_row) as cursor:
        result = cursor.execute(query).fetchone()

    return result