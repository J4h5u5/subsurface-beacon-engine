import os, uuid, aiofiles
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import GalleryItem
from schemas import GalleryCreate, GalleryUpdate, GalleryResponse, ReorderRequest
from deps import get_db, require_admin
from typing import Optional

router = APIRouter(prefix="/api/gallery", tags=["gallery"])
UPLOADS_DIR = os.getenv("UPLOADS_DIR", "./uploads")


@router.get("/", response_model=list[GalleryResponse])
async def list_gallery(tag: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    q = select(GalleryItem).where(GalleryItem.hidden == False).order_by(GalleryItem.sort_order)
    if tag:
        q = q.where(GalleryItem.tag == tag)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/{item_id}", response_model=GalleryResponse)
async def get_gallery_item(item_id: str, db: AsyncSession = Depends(get_db)):
    item = await db.get(GalleryItem, item_id)
    if not item or item.hidden:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.post("/", response_model=GalleryResponse, status_code=201, dependencies=[Depends(require_admin)])
async def create_gallery_item(body: GalleryCreate, db: AsyncSession = Depends(get_db)):
    item = GalleryItem(**body.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.put("/{item_id}", response_model=GalleryResponse, dependencies=[Depends(require_admin)])
async def update_gallery_item(item_id: str, body: GalleryUpdate, db: AsyncSession = Depends(get_db)):
    item = await db.get(GalleryItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(item, field, value)
    await db.commit()
    await db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204, dependencies=[Depends(require_admin)])
async def delete_gallery_item(item_id: str, db: AsyncSession = Depends(get_db)):
    item = await db.get(GalleryItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    await db.delete(item)
    await db.commit()


@router.put("/reorder", response_model=list[GalleryResponse], dependencies=[Depends(require_admin)])
async def reorder_gallery(body: ReorderRequest, db: AsyncSession = Depends(get_db)):
    for i, item_id in enumerate(body.ids):
        item = await db.get(GalleryItem, item_id)
        if item:
            item.sort_order = i
    await db.commit()
    result = await db.execute(select(GalleryItem).order_by(GalleryItem.sort_order))
    return result.scalars().all()


@router.post("/{item_id}/image", response_model=GalleryResponse, dependencies=[Depends(require_admin)])
async def upload_image(item_id: str, file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    item = await db.get(GalleryItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(status_code=400, detail="Unsupported image format")
    filename = f"{item_id}_{uuid.uuid4().hex[:8]}{ext}"
    path = os.path.join(UPLOADS_DIR, "images", filename)
    async with aiofiles.open(path, "wb") as f:
        await f.write(await file.read())
    item.image_path = f"/uploads/images/{filename}"
    await db.commit()
    await db.refresh(item)
    return item
