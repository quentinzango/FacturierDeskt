from enum import Enum
from sqlalchemy import Column, Integer, String, Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship
from app.database.database import Base

class UnitType(str, Enum):
    """Types d'unités de conditionnement"""
    UNITE = "unité"
    KILOGRAMME = "kg"
    GRAMME = "g"
    LITRE = "L"
    METRE = "m"
    CARTON = "carton"
    LOT = "lot"
    SAC = "sac"

class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String, nullable=False, unique=True)
    description = Column(String, nullable=True)
    
    # Relation avec les produits
    products = relationship("Product", back_populates="category")

    def __repr__(self):
        return f"<Category(id={self.id}, nom='{self.nom}')>"
