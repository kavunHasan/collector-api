from fastapi import FastAPI
from app.scraper import collect_items
from app.database import engine, Base
from app.database import SessionLocal   
from app.models import Item
from fastapi import Query
from sqlalchemy import func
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
@app.get("/stats")
def get_stats():
    """Statiksel veriler"""
    db = SessionLocal()
    try:
        result = db.query(
            func.count(Item.id),
            func.min(Item.price),
            func.max(Item.price),
            func.avg(Item.price)
        ).one()
        return {
            "total_items": result[0],
            "min_price": round(result[1] or 0, 2),
            "max_price": round(result[2] or 0, 2),
            "avg_price": round(result[3] or 0, 2)
        }
    finally:
        db.close()
@app.get("/items")
def get_items(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    min_price: float = Query(None),
    max_price: float = Query(None),
    search: str = Query(None),
    sort: str = Query("id")
):
    db = SessionLocal()
    try:
        query = db.query(Item)
            
        if min_price is not None:
                query = query.filter(Item.price >= min_price)
        if max_price is not None:
                query = query.filter(Item.price <= max_price)
        if search:
                query = query.filter(Item.title.ilike(f"%{search}%"))
        if sort == "price_asc":
                query = query.order_by(Item.price.asc())
        elif sort == "price_desc":
                query = query.order_by(Item.price.desc())
        elif sort == "title_asc":
                query = query.order_by(Item.title.asc())
        elif sort == "title_desc":
                query = query.order_by(Item.title.desc())
        items = query.offset(offset).limit(limit).all()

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
