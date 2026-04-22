from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import Artist
from schemas import ArtistUpdate, ArtistResponse
from deps import get_db, require_admin

router = APIRouter(prefix="/api/artist", tags=["artist"])


async def _get_artist(db: AsyncSession) -> Artist:
    result = await db.execute(select(Artist).where(Artist.id == 1))
    artist = result.scalar_one_or_none()
    if not artist:
        raise HTTPException(status_code=404, detail="Artist profile not found")
    return artist


@router.get("/", response_model=ArtistResponse)
async def get_artist(db: AsyncSession = Depends(get_db)):
    return await _get_artist(db)


@router.put("/", response_model=ArtistResponse, dependencies=[Depends(require_admin)])
async def update_artist(body: ArtistUpdate, db: AsyncSession = Depends(get_db)):
    artist = await _get_artist(db)
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(artist, field, value)
    await db.commit()
    await db.refresh(artist)
    return artist
