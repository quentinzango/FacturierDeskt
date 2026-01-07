# app/services/product_service.py
from sqlalchemy import or_
from sqlalchemy.orm import joinedload
from app.database.database import SessionLocal
from app.models.product_model import Product, StockMovement
from app.models.category_model import Category, UnitType
from datetime import datetime

def create_product(data: dict):
    """Crée un nouveau produit avec les données fournies"""
    db = SessionLocal()
    try:
        # Vérifier si la catégorie existe
        category = db.query(Category).filter(Category.id == data['category_id']).first()
        if not category:
            raise ValueError("La catégorie spécifiée n'existe pas")
        
        # Créer le produit
        product = Product(
            nom=data['nom'],
            description=data.get('description', ''),
            prix_achat=data.get('prix_achat', 0.0),
            prix_vente=data.get('prix_vente', 0.0),
            tva=data.get('tva', 20.0),
            quantite=data.get('quantite', 0.0),
            seuil_alerte=data.get('seuil_alerte', 10.0),
            unite=UnitType(data['unite']),
            category_id=category.id
        )
        
        db.add(product)
        db.commit()
        
        # Enregistrer le mouvement de stock initial si la quantité est > 0
        if product.quantite > 0:
            movement = StockMovement(
                product_id=product.id,
                type_mouvement='entree',
                quantite=product.quantite,
                prix_unitaire=product.prix_achat,
                notes="Stock initial"
            )
            db.add(movement)
            db.commit()
        
        db.refresh(product)
        return product
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def get_all_products(category_id=None, search_term=None):
    """Récupère tous les produits, avec filtrage optionnel par catégorie et terme de recherche"""
    db = SessionLocal()
    try:
        query = db.query(Product).options(joinedload(Product.category))
        
        # Filtrage par catégorie
        if category_id:
            query = query.filter(Product.category_id == category_id)
            
        # Filtrage par terme de recherche
        if search_term:
            search = f"%{search_term}%"
            query = query.filter(
                or_(
                    Product.nom.ilike(search),
                    Product.description.ilike(search)
                )
            )
            
        return query.order_by(Product.nom).all()
    finally:
        db.close()

def get_product(product_id: int):
    """Récupère un produit par son ID avec sa catégorie"""
    db = SessionLocal()
    try:
        return db.query(Product).options(joinedload(Product.category))\
                              .filter(Product.id == product_id).first()
    finally:
        db.close()

def update_product(product_id: int, data: dict):
    """Met à jour un produit existant"""
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return None
            
        # Mise à jour des champs
        for key, value in data.items():
            if hasattr(product, key) and key != 'id':
                setattr(product, key, value)
                
        db.commit()
        db.refresh(product)
        return product
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def delete_product(product_id: int):
    """Supprime un produit et ses mouvements de stock associés"""
    db = SessionLocal()
    try:
        # Supprimer d'abord les mouvements de stock
        db.query(StockMovement).filter(StockMovement.product_id == product_id).delete()
        
        # Puis supprimer le produit
        product = db.query(Product).filter(Product.id == product_id).first()
        if product:
            db.delete(product)
            db.commit()
            return True
        return False
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def get_categories():
    """Récupère toutes les catégories"""
    db = SessionLocal()
    try:
        return db.query(Category).order_by(Category.nom).all()
    finally:
        db.close()

def create_category(nom: str, description: str = None):
    """Crée une nouvelle catégorie"""
    db = SessionLocal()
    try:
        category = Category(nom=nom, description=description)
        db.add(category)
        db.commit()
        db.refresh(category)
        return category
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def update_stock(product_id: int, quantite: float, type_mouvement: str, **kwargs):
    """Met à jour le stock d'un produit et enregistre le mouvement"""
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise ValueError("Produit non trouvé")
            
        # Mise à jour de la quantité en stock
        if type_mouvement == 'entree':
            product.quantite += quantite
        elif type_mouvement == 'sortie':
            if product.quantite < quantite:
                raise ValueError("Stock insuffisant")
            product.quantite -= quantite
        else:
            raise ValueError("Type de mouvement invalide")
            
        # Création du mouvement de stock
        movement = StockMovement(
            product_id=product_id,
            type_mouvement=type_mouvement,
            quantite=quantite,
            prix_unitaire=kwargs.get('prix_unitaire', product.prix_achat),
            fournisseur=kwargs.get('fournisseur'),
            client=kwargs.get('client'),
            facture=kwargs.get('facture'),
            notes=kwargs.get('notes')
        )
        
        db.add(movement)
        db.commit()
        db.refresh(product)
        return product
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()
