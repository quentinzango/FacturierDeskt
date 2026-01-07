# app/database/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config.settings import DATABASE_PATH

# 🔹 Création du moteur SQLite
engine = create_engine(f"sqlite:///{DATABASE_PATH}", connect_args={"check_same_thread": False})

# 🔹 Session pour les opérations CRUD
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 🔹 Base pour les modèles
Base = declarative_base()
