import os, uuid, aiofiles
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import Track
from schemas import TrackCreate, TrackUpdate, TrackResponse, ReorderRequest
from deps import get_db, require_admin

router = APIRouter(prefix="/api/tracks", tags=["tracks"])
UPLOADS_DIR = os.getenv("UPLOADS_DIR", "./uploads")


@router.get("/", response_model=list[TrackResponse])
async def list_tracks(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Track).order_by(Track.sort_order))
    return result.scalars().all()


@router.get("/{track_id}", response_model=TrackResponse)
async def get_track(track_id: str, db: AsyncSession = Depends(get_db)):
    track = await db.get(Track, track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    return track


@router.post("/", response_model=TrackResponse, status_code=201, dependencies=[Depends(require_admin)])
async def create_track(body: TrackCreate, db: AsyncSession = Depends(get_db)):
    track = Track(**body.model_dump())
    db.add(track)
    await db.commit()
    await db.refresh(track)
    return track


@router.put("/{track_id}", response_model=TrackResponse, dependencies=[Depends(require_admin)])
async def update_track(track_id: str, body: TrackUpdate, db: AsyncSession = Depends(get_db)):
    track = await db.get(Track, track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(track, field, value)
    await db.commit()
    await db.refresh(track)
    return track


@router.delete("/{track_id}", status_code=204, dependencies=[Depends(require_admin)])
async def delete_track(track_id: str, db: AsyncSession = Depends(get_db)):
    track = await db.get(Track, track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    await db.delete(track)
    await db.commit()


@router.patch("/{track_id}/hot", response_model=TrackResponse, dependencies=[Depends(require_admin)])
async def toggle_hot(track_id: str, db: AsyncSession = Depends(get_db)):
    track = await db.get(Track, track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    track.hot = not track.hot
    await db.commit()
    await db.refresh(track)
    return track


@router.put("/reorder", response_model=list[TrackResponse], dependencies=[Depends(require_admin)])
async def reorder_tracks(body: ReorderRequest, db: AsyncSession = Depends(get_db)):
    for i, track_id in enumerate(body.ids):
        track = await db.get(Track, track_id)
        if track:
            track.sort_order = i
    await db.commit()
    result = await db.execute(select(Track).order_by(Track.sort_order))
    return result.scalars().all()


@router.post("/{track_id}/audio", response_model=TrackResponse, dependencies=[Depends(require_admin)])
async def upload_audio(track_id: str, file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    track = await db.get(Track, track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in {".mp3", ".wav", ".flac", ".aiff"}:
        raise HTTPException(status_code=400, detail="Unsupported audio format")
    filename = f"{track_id}_{uuid.uuid4().hex[:8]}{ext}"
    path = os.path.join(UPLOADS_DIR, "audio", filename)
    async with aiofiles.open(path, "wb") as f:
        await f.write(await file.read())
    track.audio_path = f"/uploads/audio/{filename}"
    await db.commit()
    await db.refresh(track)
    return track
