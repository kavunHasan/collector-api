from sqlalchemy import Column, Integer, String, Float, UniqueConstraint
from app.database import Base
from datetime import datetime
from sqlalchemy import DateTime
from sqlalchemy.orm import relationship
from sqlalchemy import ForeignKey


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    source_url = Column(String, nullable=False, unique=True)
    image_url = Column(String, nullable=True)
    price_histories = relationship("PriceHistory", back_populates="item")

    __table_args__ = (
        UniqueConstraint("source_url", name="uq_source_url"),
    )
class PriceHistory(Base):
    __tablename__ = "price_histories"
    
    id = Column(Integer, primary_key=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    price = Column(Float, nullable=False)
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    item = relationship("Item", back_populates="price_histories")
