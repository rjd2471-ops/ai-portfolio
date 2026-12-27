from psycopg import Connection
from psycopg.rows import dict_row


# Retrieve all skills from the database.
def get_all_skills(connection: Connection):

    query = """
        SELECT
            name,
            category,
            proficiency,
            display_order
        FROM public.skills
        ORDER BY display_order ASC, name ASC;
    """

    with connection.cursor(row_factory=dict_row) as cursor:

        result = cursor.execute(query).fetchall()

    return result