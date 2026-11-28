from datetime import datetime, timezone
import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response

from app.database import get_db
from app.schemas import TaskInput, TaskOutput, TaskUpdate
from app.security import get_current_user


router = APIRouter(prefix="/tasks", tags=["Tugas"])


def find_task(db, task_id, user_id):
    # user_id berasal dari token, bukan dari input pengguna.
    task = db.execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id)
    ).fetchone()
    if task is None:
        # Tugas milik orang lain juga dianggap tidak ditemukan.
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan.")
    return dict(task)


@router.post("", response_model=TaskOutput, status_code=201, summary="Tambah tugas")
def create_task(
    data: TaskInput,
    user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
):
    now = datetime.now(timezone.utc).isoformat()
    cursor = db.execute(
        """INSERT INTO tasks (user_id, title, description, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?)""",
        (user["id"], data.title, data.description, now, now),
    )
    return find_task(db, cursor.lastrowid, user["id"])


@router.get("", response_model=list[TaskOutput], summary="Lihat daftar tugas sendiri")
def list_tasks(
    completed: bool | None = Query(default=None, description="Filter tugas selesai/belum selesai"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
):
    if completed is None:
        rows = db.execute(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY id DESC LIMIT ? OFFSET ?",
            (user["id"], limit, offset),
        ).fetchall()
    else:
        rows = db.execute(
            """SELECT * FROM tasks WHERE user_id = ? AND completed = ?
               ORDER BY id DESC LIMIT ? OFFSET ?""",
            (user["id"], completed, limit, offset),
        ).fetchall()
    return [dict(row) for row in rows]


@router.get("/{task_id}", response_model=TaskOutput, summary="Lihat satu tugas")
def get_task(
    task_id: int = Path(ge=1),
    user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
):
    return find_task(db, task_id, user["id"])


@router.patch("/{task_id}", response_model=TaskOutput, summary="Ubah sebagian data tugas")
def update_task(
    data: TaskUpdate,
    task_id: int = Path(ge=1),
    user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
):
    task = find_task(db, task_id, user["id"])
    changes = data.model_dump(exclude_unset=True)
    task.update(changes)
    db.execute(
        """UPDATE tasks SET title = ?, description = ?, completed = ?, updated_at = ?
           WHERE id = ? AND user_id = ?""",
        (
            task["title"], task["description"], task["completed"],
            datetime.now(timezone.utc).isoformat(), task_id, user["id"],
        ),
    )
    return find_task(db, task_id, user["id"])


@router.delete("/{task_id}", status_code=204, summary="Hapus tugas")
def delete_task(
    task_id: int = Path(ge=1),
    user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
):
    find_task(db, task_id, user["id"])
    db.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user["id"]))
    return Response(status_code=204)
