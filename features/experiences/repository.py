from psycopg import Connection
from psycopg.rows import dict_row


# Retrieve all experience records from the database.
def get_all_experiences(connection: Connection):

    query = """
        SELECT
            organization,
            role,
            description,
            start_date,
            end_date
        FROM public.experiences
        ORDER BY start_date DESC NULLS LAST;
    """

    with connection.cursor(row_factory=dict_row) as cursor:

        result = cursor.execute(query).fetchall()

    return result