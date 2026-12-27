import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile

from features.admin import repository
from features.admin.auth import require_admin, supabase

# Every route here requires the admin login.
router = APIRouter(prefix="/admin", dependencies=[Depends(require_admin)])

BUCKET = "private-files"
MAX_SIZE = 5 * 1024 * 1024
# Allowed types: (extension, first bytes of a real file)
ALLOWED = {
    "application/pdf": ("pdf", b"%PDF"),
    "image/png": ("png", b"\x89PNG"),
    "image/jpeg": ("jpg", b"\xff\xd8\xff"),
}


@router.post("/files", status_code=201)
def upload_file(file: UploadFile, request: Request):
    data = file.file.read(MAX_SIZE + 1)
    if len(data) > MAX_SIZE:
        raise HTTPException(413, "File is larger than 5 MB.")

    rule = ALLOWED.get(file.content_type)
    if not rule or not data.startswith(rule[1]):
        raise HTTPException(415, "Only PDF, PNG and JPG are allowed.")

    path = f"{uuid.uuid4()}.{rule[0]}"
    supabase.storage.from_(BUCKET).upload(path, data, {"content-type": file.content_type})

    try:
        with request.app.state.db_pool.connection() as connection:
            repository.add_file(connection, file.filename, path, file.content_type, len(data))
    except Exception:
        supabase.storage.from_(BUCKET).remove([path])  # no orphan files
        raise
    return {"message": "Uploaded"}


@router.get("/files")
def read_files(request: Request):
    with request.app.state.db_pool.connection() as connection:
        return repository.list_files(connection)


@router.get("/files/{file_id}/url")
def file_url(file_id: int, request: Request):
    with request.app.state.db_pool.connection() as connection:
        path = repository.get_path(connection, file_id)
    if not path:
        raise HTTPException(404, "File not found.")
    # The link expires after 60 seconds.
    signed = supabase.storage.from_(BUCKET).create_signed_url(path, 60)
    return {"url": signed["signedURL"]}


@router.delete("/files/{file_id}")
def remove_file(file_id: int, request: Request):
    with request.app.state.db_pool.connection() as connection:
        path = repository.get_path(connection, file_id)
        if not path:
            raise HTTPException(404, "File not found.")
        # Remove the file first. If this fails, the record stays for a retry.
        supabase.storage.from_(BUCKET).remove([path])
        repository.delete_file(connection, file_id)
    return {"message": "Deleted"}