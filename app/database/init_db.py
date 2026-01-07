# app/database/init_db.py
from app.database.database import engine, Base
from app.models.client import Client
from app.models.product_model import Product

# 🔹 Crée toutes les tables si elles n'existent pas
Base.metadata.create_all(bind=engine)

print("✅ Base de données initialisée avec succès !")
