from sqlalchemy import Column, Integer, String, Float, UniqueConstraint
from app.database import Base

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    source_url = Column(String, nullable=False, unique=True)
    image_url = Column(String, nullable=True)

    __table_args__ = (
        UniqueConstraint("source_url", name="uq_source_url"),
    )

