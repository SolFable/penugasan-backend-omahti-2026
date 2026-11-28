from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
import sqlite3

from app import config
from app.database import get_db, init_db
from app.routers import auth, tasks


@asynccontextmanager
async def lifespan(app: FastAPI):
    config.check_config()
    init_db()
    yield


app = FastAPI(
    title="Catatan Tugas API",
    description="API sederhana untuk menyimpan tugas pribadi. Daftar, login, lalu gunakan token Bearer.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(auth.router)
app.include_router(tasks.router)


@app.get("/", tags=["Umum"], summary="Informasi aplikasi")
def home():
    return {"message": "Selamat datang di Catatan Tugas API", "documentation": "/docs"}


@app.get("/health", tags=["Umum"], summary="Periksa aplikasi dan koneksi database")
def health(db: sqlite3.Connection = Depends(get_db)):
    db.execute("SELECT 1").fetchone()
    return {"status": "ok"}
