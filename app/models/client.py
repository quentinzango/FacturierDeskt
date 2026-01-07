from enum import Enum
from sqlalchemy import Column, Integer, String, Enum as SQLAlchemyEnum
from app.database.database import Base


class ClientType(str, Enum):
    PARTICULIER = "particulier"
    ENTREPRISE = "entreprise"


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(SQLAlchemyEnum(ClientType), nullable=False, default=ClientType.PARTICULIER)
    nom = Column(String, nullable=False)
    telephone = Column(String)
    email = Column(String)
    adresse = Column(String)
    # Champs spécifiques aux entreprises
    siret = Column(String, nullable=True)
    raison_sociale = Column(String, nullable=True)

    def __repr__(self):
        return f"<Client(id={self.id}, type='{self.type}', nom='{self.nom}')>"
