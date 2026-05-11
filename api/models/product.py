from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from api.database.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(Text, nullable=True)
    price_cents = Column(Integer, nullable=False)
    created_by_admin_id = Column(Integer, ForeignKey("customers.id"), nullable=False)

    created_by_admin = relationship("Customer")
