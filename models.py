from sqlalchemy import Column, String, Integer, Boolean, Text, DateTime, JSON
from sqlalchemy.sql import func
from database import Base


class Track(Base):
    __tablename__ = "tracks"
    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    release = Column(String, default="")
    bpm = Column(Integer, default=0)
    key = Column(String, default="")
    dur = Column(String, default="00:00")
    orbit = Column(Integer, default=200)
    size = Column(Integer, default=24)
    angle = Column(Integer, default=0)
    color = Column(String, default="#7a5cff")
    tone = Column(String, default="")
    hot = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)
    audio_path = Column(String, nullable=True)


class GalleryItem(Base):
    __tablename__ = "gallery"
    id = Column(String, primary_key=True)
    tag = Column(String, default="")
    loc = Column(String, default="")
    date = Column(String, default="")
    variant = Column(String, default="v1")
    width = Column(String, default="")
    label = Column(String, default="")
    hot = Column(Boolean, default=False)
    hidden = Column(Boolean, default=False)
    image_path = Column(String, nullable=True)
    sort_order = Column(Integer, default=0)


class Note(Base):
    __tablename__ = "notes"
    id = Column(String, primary_key=True)
    from_name = Column(String, default="anon")
    freq = Column(String, default="440 hz")
    text = Column(Text)
    hot = Column(Boolean, default=False)
    hidden = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())


class Artist(Base):
    __tablename__ = "artist"
    id = Column(Integer, primary_key=True, default=1)
    name = Column(String, default="")
    alias = Column(String, default="")
    callsign = Column(String, default="")
    location = Column(String, default="")
    coords = Column(String, default="")
    since = Column(String, default="")
    tagline = Column(String, default="")
    genres = Column(JSON, default=list)


class EventDate(Base):
    __tablename__ = "dates"
    id = Column(String, primary_key=True)
    date = Column(String)
    city = Column(String)
    venue = Column(String)
    status = Column(String, default="TBC")


class Link(Base):
    __tablename__ = "links"
    label = Column(String, primary_key=True)
    handle = Column(String, default="")
    url = Column(String, default="")
