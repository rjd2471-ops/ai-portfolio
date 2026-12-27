from psycopg import Connection
from psycopg.rows import dict_row


# Retrieve all achievement records from the database.
def get_all_achievements(connection: Connection):

    query = """
        SELECT
            title,
            description,
            date,
            credential_url
        FROM public.achievements
        ORDER BY date DESC NULLS LAST;
    """

    with connection.cursor(row_factory=dict_row) as cursor:

        result = cursor.execute(query).fetchall()

    return result