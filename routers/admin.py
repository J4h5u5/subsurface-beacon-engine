from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from models import Track, GalleryItem, Note
from schemas import LoginRequest, TokenResponse
from auth import verify_credentials, create_token
from deps import get_db, require_admin
from fastapi import HTTPException, status

router = APIRouter(prefix="/api/auth", tags=["auth"])
stats_router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest):
    if not verify_credentials(body.username, body.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return TokenResponse(access_token=create_token(body.username))


@router.post("/logout")
async def logout(_: dict = Depends(require_admin)):
    return {"detail": "logged out"}


@stats_router.get("/stats", dependencies=[Depends(require_admin)])
async def get_stats(db: AsyncSession = Depends(get_db)):
    track_count = await db.scalar(select(func.count()).select_from(Track))
    hot_tracks = await db.scalar(select(func.count()).select_from(Track).where(Track.hot == True))
    gallery_count = await db.scalar(select(func.count()).select_from(GalleryItem))
    note_count = await db.scalar(select(func.count()).select_from(Note))
    hot_notes = await db.scalar(select(func.count()).select_from(Note).where(Note.hot == True))
    hidden_notes = await db.scalar(select(func.count()).select_from(Note).where(Note.hidden == True))
    return {
        "tracks": track_count,
        "hot_tracks": hot_tracks,
        "gallery": gallery_count,
        "notes": note_count,
        "hot_notes": hot_notes,
        "hidden_notes": hidden_notes,
        "visible_notes": note_count - hidden_notes,
    }
