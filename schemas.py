from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional
from datetime import datetime


# ── Tracks ───────────────────────────────────────────────────────────────────

class TrackBase(BaseModel):
    title: str
    release: str = ""
    bpm: int = 0
    key: str = ""
    dur: str = "00:00"
    orbit: int = 200
    size: int = 24
    angle: int = 0
    color: str = "#7a5cff"
    tone: str = ""
    hot: bool = False
    sort_order: int = 0
    audio_path: Optional[str] = None

class TrackCreate(TrackBase):
    id: str

class TrackUpdate(BaseModel):
    title: Optional[str] = None
    release: Optional[str] = None
    bpm: Optional[int] = None
    key: Optional[str] = None
    dur: Optional[str] = None
    orbit: Optional[int] = None
    size: Optional[int] = None
    angle: Optional[int] = None
    color: Optional[str] = None
    tone: Optional[str] = None
    hot: Optional[bool] = None
    sort_order: Optional[int] = None

class TrackResponse(TrackBase):
    id: str
    model_config = ConfigDict(from_attributes=True)


# ── Gallery ───────────────────────────────────────────────────────────────────

class GalleryBase(BaseModel):
    tag: str = ""
    loc: str = ""
    date: str = ""
    variant: str = "v1"
    width: str = ""
    label: str = ""
    hot: bool = False
    hidden: bool = False
    image_path: Optional[str] = None
    sort_order: int = 0

class GalleryCreate(GalleryBase):
    id: str

class GalleryUpdate(BaseModel):
    tag: Optional[str] = None
    loc: Optional[str] = None
    date: Optional[str] = None
    variant: Optional[str] = None
    width: Optional[str] = None
    label: Optional[str] = None
    hot: Optional[bool] = None
    hidden: Optional[bool] = None
    sort_order: Optional[int] = None

class GalleryResponse(GalleryBase):
    id: str
    model_config = ConfigDict(from_attributes=True)


# ── Notes ─────────────────────────────────────────────────────────────────────

class NoteCreate(BaseModel):
    from_name: str = "anon"
    freq: str = "440 hz"
    text: str

    @field_validator("text")
    @classmethod
    def text_max_length(cls, v: str) -> str:
        if len(v) > 200:
            raise ValueError("max 200 characters")
        return v

class NoteAdminUpdate(BaseModel):
    from_name: Optional[str] = None
    freq: Optional[str] = None
    text: Optional[str] = None
    hot: Optional[bool] = None
    hidden: Optional[bool] = None

class NoteResponse(BaseModel):
    id: str
    from_name: str
    freq: str
    text: str
    hot: bool
    hidden: bool
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


# ── Artist ────────────────────────────────────────────────────────────────────

class ArtistUpdate(BaseModel):
    name: Optional[str] = None
    alias: Optional[str] = None
    callsign: Optional[str] = None
    location: Optional[str] = None
    coords: Optional[str] = None
    since: Optional[str] = None
    tagline: Optional[str] = None
    genres: Optional[list[str]] = None

class ArtistResponse(BaseModel):
    name: str
    alias: str
    callsign: str
    location: str
    coords: str
    since: str
    tagline: str
    genres: list[str]
    model_config = ConfigDict(from_attributes=True)


# ── Dates ─────────────────────────────────────────────────────────────────────

class DateCreate(BaseModel):
    id: str
    date: str
    city: str
    venue: str
    status: str = "TBC"

class DateUpdate(BaseModel):
    date: Optional[str] = None
    city: Optional[str] = None
    venue: Optional[str] = None
    status: Optional[str] = None

class DateResponse(DateCreate):
    model_config = ConfigDict(from_attributes=True)


# ── Links ─────────────────────────────────────────────────────────────────────

class LinkUpdate(BaseModel):
    handle: Optional[str] = None
    url: Optional[str] = None

class LinkResponse(BaseModel):
    label: str
    handle: str
    url: str
    model_config = ConfigDict(from_attributes=True)


# ── Auth ──────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Admin ─────────────────────────────────────────────────────────────────────

class ReorderRequest(BaseModel):
    ids: list[str]
