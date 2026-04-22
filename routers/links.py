from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import Link
from schemas import LinkUpdate, LinkResponse
from deps import get_db, require_admin

router = APIRouter(prefix="/api/links", tags=["links"])


@router.get("/", response_model=list[LinkResponse])
async def list_links(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Link))
    return result.scalars().all()


@router.put("/{label}", response_model=LinkResponse, dependencies=[Depends(require_admin)])
async def update_link(label: str, body: LinkUpdate, db: AsyncSession = Depends(get_db)):
    link = await db.get(Link, label)
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(link, field, value)
    await db.commit()
    await db.refresh(link)
    return link
