from datetime import datetime, timezone
import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from app import config
from app.database import get_db
from app.schemas import LoginInput, RegisterInput, TokenOutput, UserOutput
from app.security import create_token, dummy_hash, get_current_user, password_hasher


router = APIRouter(prefix="/auth", tags=["Akun"])


@router.post("/register", response_model=UserOutput, status_code=201, summary="Daftar akun baru")
def register(data: RegisterInput, db: sqlite3.Connection = Depends(get_db)):
    password_hash = password_hasher.hash(data.password)
    created_at = datetime.now(timezone.utc).isoformat()
    try:
        cursor = db.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (data.username, password_hash, created_at),
        )
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Username sudah digunakan.") from None
    return {"id": cursor.lastrowid, "username": data.username, "created_at": created_at}


@router.post("/login", response_model=TokenOutput, summary="Login dan dapatkan token")
def login(data: LoginInput, db: sqlite3.Connection = Depends(get_db)):
    user = db.execute("SELECT * FROM users WHERE username = ?", (data.username.lower(),)).fetchone()
    stored_hash = user["password_hash"] if user else dummy_hash
    password_matches = password_hasher.verify(data.password, stored_hash)
    if not password_matches or user is None:
        raise HTTPException(
            status_code=401,
            detail="Username atau password salah.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {
        "access_token": create_token(user["id"]),
        "token_type": "bearer",
        "expires_in": config.TOKEN_EXPIRE_MINUTES * 60,
    }


@router.get("/me", response_model=UserOutput, summary="Lihat akun yang sedang login")
def me(user: dict = Depends(get_current_user)):
    return user
