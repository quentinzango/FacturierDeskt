# app/models/product_model.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
from app.database.database import Base
from .category_model import UnitType

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String, index=True, nullable=False, unique=True)
    description = Column(String, nullable=True)
    prix_achat = Column(Float, default=0.0)  # Prix d'achat HT
    prix_vente = Column(Float, nullable=False)   # Prix de vente HT
    tva = Column(Float, default=20.0)        # Taux de TVA en pourcentage
    quantite = Column(Float, default=0.0)     # Quantité en stock
    seuil_alerte = Column(Float, default=10.0) # Seuil d'alerte de stock
    unite = Column(Enum(UnitType), nullable=False, default=UnitType.UNITE)
    
    # Clé étrangère vers la catégorie
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    category = relationship("Category", back_populates="products")
    
    # Relations avec les mouvements de stock
    stock_movements = relationship("StockMovement", back_populates="product")

    def __repr__(self):
        return f"<Product(id={self.id}, reference='{self.reference}', nom='{self.nom}')>"


class StockMovement(Base):
    """Table pour suivre les entrées/sorties de stock"""
    __tablename__ = "stock_movements"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    date_mouvement = Column(DateTime, default=datetime.utcnow)
    type_mouvement = Column(String, nullable=False)  # 'entree' ou 'sortie'
    quantite = Column(Float, nullable=False)
    prix_unitaire = Column(Float, nullable=False)  # Prix à l'unité au moment du mouvement
    fournisseur = Column(String, nullable=True)    # Fournisseur pour les entrées
    client = Column(String, nullable=True)         # Client pour les sorties
    facture = Column(String, nullable=True)        # Référence de facture
    notes = Column(String, nullable=True)
    
    # Relation avec le produit
    product = relationship("Product", back_populates="stock_movements")
