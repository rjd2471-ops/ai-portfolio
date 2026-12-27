import uuid
from contextlib import contextmanager

import psycopg
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from psycopg import sql
from psycopg.rows import dict_row

from features.admin.auth import require_admin, supabase

router = APIRouter(prefix="/admin/content", dependencies=[Depends(require_admin)])

# table: (editable columns, sort order)
TABLES = {
    "projects": (["title", "slug", "summary", "description", "github_url",
                  "demo_url", "image_url", "status"], "created_at DESC"),
    "skills": (["name", "category", "proficiency", "display_order"], "display_order, name"),
    "education": (["institution", "degree", "field", "start_year", "end_year",
                   "score", "description"], "start_year DESC"),
    "achievements": (["title", "description", "date", "credential_url"], "date DESC"),
    "profile": (["name", "headline", "bio", "email", "location", "github_url",
                 "linkedin_url", "resume_url"], "id"),
}


@contextmanager
def database(request: Request):
    try:
        with request.app.state.db_pool.connection() as connection:
            yield connection.cursor(row_factory=dict_row)
    except psycopg.IntegrityError:
        raise HTTPException(409, "Duplicate or missing required value.")
    except psycopg.DataError:
        raise HTTPException(400, "A value has the wrong format.")


def clean(resource: str, body: dict):
    if resource not in TABLES:
        raise HTTPException(404, "Unknown section.")
    data = {}
    for column in TABLES[resource][0]:
        if column in body:
            value = body[column]
            data[column] = (value.strip() or None) if isinstance(value, str) else value
    return data


@router.post("/upload-image")
def upload_image(file: UploadFile):
    types = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}
    data = file.file.read(5 * 1024 * 1024 + 1)
    if file.content_type not in types or len(data) > 5 * 1024 * 1024:
        raise HTTPException(415, "Use PNG, JPG or WebP under 5 MB.")
    path = f"{uuid.uuid4()}.{types[file.content_type]}"
    bucket = supabase.storage.from_("public-images")
    bucket.upload(path, data, {"content-type": file.content_type})
    return {"url": bucket.get_public_url(path)}


@router.get("/projects/{project_id}/skills")
def get_links(project_id: str, request: Request):
    with database(request) as cursor:
        rows = cursor.execute(
            "SELECT skill_id FROM public.project_skills WHERE project_id = %s",
            (project_id,)).fetchall()
    return [row["skill_id"] for row in rows]


@router.put("/projects/{project_id}/skills")
def set_links(project_id: str, skill_ids: list[str], request: Request):
    with database(request) as cursor:
        cursor.execute("DELETE FROM public.project_skills WHERE project_id = %s", (project_id,))
        for skill_id in skill_ids:
            cursor.execute(
                "INSERT INTO public.project_skills (project_id, skill_id) VALUES (%s, %s)",
                (project_id, skill_id))
    return {"message": "Saved"}


@router.get("/{resource}")
def read_items(resource: str, request: Request):
    clean(resource, {})
    query = sql.SQL("SELECT * FROM public.{} ORDER BY {}").format(
        sql.Identifier(resource), sql.SQL(TABLES[resource][1]))
    with database(request) as cursor:
        return cursor.execute(query).fetchall()


@router.post("/{resource}", status_code=201)
def create_item(resource: str, body: dict, request: Request):
    data = {k: v for k, v in clean(resource, body).items() if v is not None}
    if not data or resource == "profile":
        raise HTTPException(400, "Nothing to add.")
    query = sql.SQL("INSERT INTO public.{} ({}) VALUES ({}) RETURNING id").format(
        sql.Identifier(resource),
        sql.SQL(", ").join(map(sql.Identifier, data)),
        sql.SQL(", ").join([sql.Placeholder()] * len(data)))
    with database(request) as cursor:
        return cursor.execute(query, list(data.values())).fetchone()


@router.put("/{resource}/{item_id}")
def update_item(resource: str, item_id: str, body: dict, request: Request):
    data = clean(resource, body)
    if not data:
        raise HTTPException(400, "Nothing to update.")
    changes = [sql.SQL("{} = %s").format(sql.Identifier(k)) for k in data]
    if resource in ("projects", "profile"):
        changes.append(sql.SQL("updated_at = now()"))
    query = sql.SQL("UPDATE public.{} SET {} WHERE id = %s RETURNING id").format(
        sql.Identifier(resource), sql.SQL(", ").join(changes))
    with database(request) as cursor:
        row = cursor.execute(query, [*data.values(), item_id]).fetchone()
    if not row:
        raise HTTPException(404, "Item not found.")
    return row


@router.delete("/{resource}/{item_id}")
def delete_item(resource: str, item_id: str, request: Request):
    clean(resource, {})
    if resource == "profile":
        raise HTTPException(400, "The profile cannot be deleted.")
    with database(request) as cursor:
        if resource in ("projects", "skills"):
            column = sql.Identifier(resource[:-1] + "_id")
            cursor.execute(sql.SQL("DELETE FROM public.project_skills WHERE {} = %s").format(column), (item_id,))
        cursor.execute(sql.SQL("DELETE FROM public.{} WHERE id = %s").format(sql.Identifier(resource)), (item_id,))
    return {"message": "Deleted"}