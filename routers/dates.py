from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import EventDate
from schemas import DateCreate, DateUpdate, DateResponse
from deps import get_db, require_admin

router = APIRouter(prefix="/api/dates", tags=["dates"])


@router.get("/", response_model=list[DateResponse])
async def list_dates(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(EventDate).order_by(EventDate.date))
    return result.scalars().all()


@router.post("/", response_model=DateResponse, status_code=201, dependencies=[Depends(require_admin)])
async def create_date(body: DateCreate, db: AsyncSession = Depends(get_db)):
    date = EventDate(**body.model_dump())
    db.add(date)
    await db.commit()
    await db.refresh(date)
    return date


@router.put("/{date_id}", response_model=DateResponse, dependencies=[Depends(require_admin)])
async def update_date(date_id: str, body: DateUpdate, db: AsyncSession = Depends(get_db)):
    date = await db.get(EventDate, date_id)
    if not date:
        raise HTTPException(status_code=404, detail="Date not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(date, field, value)
    await db.commit()
    await db.refresh(date)
    return date


@router.delete("/{date_id}", status_code=204, dependencies=[Depends(require_admin)])
async def delete_date(date_id: str, db: AsyncSession = Depends(get_db)):
    date = await db.get(EventDate, date_id)
    if not date:
        raise HTTPException(status_code=404, detail="Date not found")
    await db.delete(date)
    await db.commit()
