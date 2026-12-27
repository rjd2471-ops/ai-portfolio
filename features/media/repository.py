from psycopg import Connection
from psycopg.rows import dict_row


# Get public media metadata.
def get_all_media(connection: Connection):

    query = """
        SELECT
            file_name,
            file_type,
            file_size,
            created_at
        FROM public.media
        ORDER BY created_at DESC;
    """

    with connection.cursor(row_factory=dict_row) as cursor:
        result = cursor.execute(query).fetchall()

    return result