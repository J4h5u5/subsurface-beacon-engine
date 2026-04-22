"""Run once to populate the database with initial data from the frontend."""
import asyncio
from database import AsyncSessionLocal, create_tables
from models import Track, GalleryItem, Note, Artist, EventDate, Link
from sqlalchemy import select


TRACKS = [
    dict(id="t1", title="slow lightning",  release="emergency / 01",  bpm=72,  key="Cm",  dur="07:14", orbit=200, size=28, angle=18,  color="#7a5cff", tone="dub",       hot=False, sort_order=0),
    dict(id="t2", title="alien lullaby",   release="vinyl press",     bpm=84,  key="F#m", dur="05:48", orbit=260, size=34, angle=74,  color="#4a8fff", tone="ambient",   hot=False, sort_order=1),
    dict(id="t3", title="undertow / b2",   release="split w/ K.M.",   bpm=132, key="Gm",  dur="06:22", orbit=320, size=22, angle=140, color="#e8e9f3", tone="techno",    hot=False, sort_order=2),
    dict(id="t4", title="warning signal",  release="unreleased",      bpm=174, key="Am",  dur="04:56", orbit=380, size=40, angle=212, color="#ff6b35", tone="dnb",       hot=True,  sort_order=3),
    dict(id="t5", title="room tone",       release="emergency / 02",  bpm=60,  key="D",   dur="09:03", orbit=230, size=18, angle=280, color="#b7bbd1", tone="amb",       hot=False, sort_order=4),
    dict(id="t6", title="halogen dust",    release="single",          bpm=90,  key="Em",  dur="05:11", orbit=340, size=26, angle=330, color="#7a5cff", tone="downtempo", hot=False, sort_order=5),
]

GALLERY = [
    dict(id="g1",  tag="live",     loc="KABLYS / vilnius",   date="24.11.03", variant="v1",  width="wide", label="LIVE / FRAME 001",      hot=False, sort_order=0),
    dict(id="g2",  tag="portrait", loc="studio / dawn",       date="24.09.17", variant="v2",  width="tall", label="SELF / EXPOSURE",        hot=False, sort_order=1),
    dict(id="g3",  tag="flyer",    loc="emergency alien b2b", date="24.10.12", variant="hot", width="",     label="FLYER / NIGHT 12",       hot=True,  sort_order=2),
    dict(id="g4",  tag="record",   loc="press plant / test",  date="24.06.30", variant="v3",  width="",     label="VINYL / TEST PRESS",     hot=False, sort_order=3),
    dict(id="g5",  tag="live",     loc="SALON / warsaw",      date="24.08.02", variant="v4",  width="wide", label="LIVE / FRAME 014",       hot=False, sort_order=4),
    dict(id="g6",  tag="studio",   loc="room 3 / 4am",        date="24.05.19", variant="v1",  width="tall", label="STUDIO / ROOM 3",        hot=False, sort_order=5),
    dict(id="g7",  tag="flyer",    loc="tbc / 25.01.18",      date="25.01.18", variant="v2",  width="",     label="FLYER / UPCOMING",       hot=False, sort_order=6),
    dict(id="g8",  tag="live",     loc="warehouse / berlin",  date="24.04.07", variant="hot", width="wide", label="LIVE / BERLIN",          hot=True,  sort_order=7),
    dict(id="g9",  tag="portrait", loc="field / nowhere",     date="24.03.22", variant="v3",  width="tall", label="FIELD / LONG EXPOSURE",  hot=False, sort_order=8),
    dict(id="g10", tag="record",   loc="dub plate",           date="24.02.11", variant="v4",  width="",     label="DUBPLATE / 140 BPM",     hot=False, sort_order=9),
]

NOTES = [
    dict(id="n1",  from_name="ø / kaunas",        freq="62 hz",  text="room tone made my walls vibrate for an hour. thank you.",                              hot=False),
    dict(id="n2",  from_name="nika",               freq="174 hz", text="warning signal set at KABLYS was the only time i felt the floor breathing",            hot=True),
    dict(id="n3",  from_name="anon",               freq="108 hz", text="dub plate arrived. warped. perfect.",                                                  hot=False),
    dict(id="n4",  from_name="m. / warsaw",        freq="40 hz",  text="please do not stop.",                                                                  hot=False),
    dict(id="n5",  from_name="orbit resident",     freq="222 hz", text="slow lightning on repeat since october. everything else is noise.",                    hot=False),
    dict(id="n6",  from_name="lena",               freq="88 hz",  text="you made 300 ppl stand perfectly still at 4am. still thinking about it.",              hot=False),
    dict(id="n7",  from_name="kurtas",             freq="50 hz",  text="the 60bpm section destroyed me in the best way",                                       hot=False),
    dict(id="n8",  from_name="radio operator",     freq="440 hz", text="transmission received. signal clear.",                                                  hot=True),
    dict(id="n9",  from_name="j.",                 freq="72 hz",  text="halogen dust is my drive home forever now",                                             hot=False),
    dict(id="n10", from_name="low end believer",   freq="33 hz",  text="sub was so deep my glass of water went full dinosaur-footprint",                       hot=False),
    dict(id="n11", from_name="signal ghost",       freq="128 hz", text="emergency alien should be an actual emergency service",                                 hot=False),
    dict(id="n12", from_name="a.k.",               freq="96 hz",  text="made a whole walk around the lake to one of your mixes. 40 minutes felt like 4.",      hot=False),
]

ARTIST = dict(
    id=1,
    name="JAHSUS",
    alias="emergency alien",
    callsign="JH-001",
    location="somewhere / everywhere",
    coords="25.689° N · 55.738° E",
    since="MMXIX",
    tagline="transmitting low-frequency signals to the edge of the room",
    genres=["dub techno", "ambient", "downtempo", "drum & bass", "experimental", "leftfield"],
)

DATES = [
    dict(id="d1", date="25.04.18", city="BERLIN",  venue="warehouse / tba", status="CONFIRMED"),
    dict(id="d2", date="25.05.02", city="VILNIUS", venue="KABLYS",          status="CONFIRMED"),
    dict(id="d3", date="25.05.24", city="WARSAW",  venue="smolna",          status="HOLD"),
    dict(id="d4", date="25.06.14", city="RIGA",    venue="tbc",             status="TBC"),
]

LINKS = [
    dict(label="SOUNDCLOUD", handle="/jahsus",           url="#soundcloud"),
    dict(label="YOUTUBE",    handle="/@emergency-alien", url="#youtube"),
    dict(label="INSTAGRAM",  handle="@jahsus.space",     url="#instagram"),
    dict(label="RA",         handle="/jahsus",            url="#ra"),
    dict(label="BANDCAMP",   handle="/emergency-alien",   url="#bandcamp"),
    dict(label="BOOKING",    handle="booking@...",        url="#contact"),
]


async def seed():
    await create_tables()
    async with AsyncSessionLocal() as db:
        # skip if already seeded
        existing = await db.scalar(select(Track).limit(1))
        if existing:
            print("Database already seeded, skipping.")
            return

        for t in TRACKS:
            db.add(Track(**t))
        for g in GALLERY:
            db.add(GalleryItem(**g))
        for n in NOTES:
            db.add(Note(**n))
        db.add(Artist(**ARTIST))
        for d in DATES:
            db.add(EventDate(**d))
        for l in LINKS:
            db.add(Link(**l))

        await db.commit()
        print("Seeded: tracks, gallery, notes, artist, dates, links.")


if __name__ == "__main__":
    asyncio.run(seed())
