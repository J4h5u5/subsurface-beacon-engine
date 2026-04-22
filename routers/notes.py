import random, time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from models import Note
from schemas import NoteCreate, NoteAdminUpdate, NoteResponse
from deps import get_db, require_admin

router = APIRouter(prefix="/api/notes", tags=["notes"])


@router.get("/", response_model=list[NoteResponse])
async def list_notes(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Note).where(Note.hidden == False).order_by(Note.created_at.desc()).limit(20)
    )
    return result.scalars().all()


@router.post("/", response_model=NoteResponse, status_code=201)
async def create_note(body: NoteCreate, db: AsyncSession = Depends(get_db)):
    note = Note(
        id=f"u{int(time.time() * 1000)}",
        from_name=body.from_name,
        freq=body.freq,
        text=body.text,
        hot=random.random() < 0.15,
        hidden=False,
    )
    db.add(note)
    await db.commit()
    await db.refresh(note)
    return note


@router.get("/admin", response_model=list[NoteResponse], dependencies=[Depends(require_admin)])
async def list_notes_admin(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Note).order_by(Note.created_at.desc()))
    return result.scalars().all()


@router.put("/{note_id}", response_model=NoteResponse, dependencies=[Depends(require_admin)])
async def update_note(note_id: str, body: NoteAdminUpdate, db: AsyncSession = Depends(get_db)):
    note = await db.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(note, field, value)
    await db.commit()
    await db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=204, dependencies=[Depends(require_admin)])
async def delete_note(note_id: str, db: AsyncSession = Depends(get_db)):
    note = await db.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    await db.delete(note)
    await db.commit()


@router.patch("/{note_id}/hot", response_model=NoteResponse, dependencies=[Depends(require_admin)])
async def toggle_hot(note_id: str, db: AsyncSession = Depends(get_db)):
    note = await db.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.hot = not note.hot
    await db.commit()
    await db.refresh(note)
    return note


@router.patch("/{note_id}/hidden", response_model=NoteResponse, dependencies=[Depends(require_admin)])
async def toggle_hidden(note_id: str, db: AsyncSession = Depends(get_db)):
    note = await db.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.hidden = not note.hidden
    await db.commit()
    await db.refresh(note)
    return note
