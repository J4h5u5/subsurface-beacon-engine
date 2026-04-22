from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import os

load_dotenv()

from database import create_tables
from routers import tracks, gallery, notes, artist, dates, links
from routers.admin import router as auth_router, stats_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield


app = FastAPI(title="subsurface-beacon-engine", version="0.1.0", lifespan=lifespan)

origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:8080").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

uploads_dir = os.getenv("UPLOADS_DIR", "./uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

app.include_router(auth_router)
app.include_router(stats_router)
app.include_router(tracks.router)
app.include_router(gallery.router)
app.include_router(notes.router)
app.include_router(artist.router)
app.include_router(dates.router)
app.include_router(links.router)


@app.get("/")
async def root():
    return {"status": "transmitting", "version": "0.1.0"}
