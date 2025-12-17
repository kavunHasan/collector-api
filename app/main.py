from fastapi import FastAPI
from app.scraper import collect_items
from app.database import engine, Base
from app.database import SessionLocal   
from app.models import Item
from fastapi import Query
app = FastAPI()


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
@app.get("/collect")
def collect(max_pages: int = Query(10, ge=1, le=50)):
    """
    Web scraping başlat
    - max_pages: Kaç sayfa çekilsin (default: 10 = ~200 kitap)
    """
    result = collect_items(max_pages)
    return {
        "status": "ok",
        "new_items": result
    }
@app.get("/items")
def get_items(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    db = SessionLocal()
    try:
        items = (
            db.query(Item)
            .offset(offset)
            .limit(limit)
            .all()
        )

        return {
            "count": len(items),
            "items": [
                {
                    "id": i.id,
                    "title": i.title,
                    "price": i.price,
                    "image_url": i.image_url,
                    "source_url": i.source_url
                }
                for i in items
            ]
        }
    finally:
        db.close()
