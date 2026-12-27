from psycopg import Connection
from psycopg.rows import dict_row

# Retrieve all education records from the database.
def get_all_education(connection: Connection):

    query = """
        SELECT
            institution,
            degree,
            field,
            start_year,
            end_year,
            score,
            description
        FROM public.education
        ORDER BY start_year DESC NULLS LAST;
    """

    with connection.cursor(row_factory=dict_row) as cursor:
        result = cursor.execute(query).fetchall()

    return result