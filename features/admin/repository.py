from psycopg.rows import dict_row


def add_file(connection, name, path, file_type, size):
    connection.execute(
        """INSERT INTO public.admin_files
           (file_name, storage_path, file_type, file_size)
           VALUES (%s, %s, %s, %s)""",
        (name, path, file_type, size),
    )


def list_files(connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(
            """SELECT id, file_name, file_size, created_at
               FROM public.admin_files ORDER BY id DESC"""
        ).fetchall()


def delete_file(connection, file_id):
    connection.execute("DELETE FROM public.admin_files WHERE id = %s", (file_id,))


def get_path(connection, file_id):
    row = connection.execute(
        "SELECT storage_path FROM public.admin_files WHERE id = %s", (file_id,)
    ).fetchone()
    if not row:
        return None
    return row["storage_path"] if isinstance(row, dict) else row[0]