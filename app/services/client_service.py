"""
Service pour gérer la logique client (CRUD)
"""

from sqlalchemy import or_
from app.database.database import SessionLocal
from app.models.client import Client, ClientType

def create_client(data):
    """Crée un nouveau client avec les données fournies"""
    session = SessionLocal()
    try:
        client_data = {
            "type": data.get("type", ClientType.PARTICULIER),
            "nom": data.get("nom"),
            "telephone": data.get("telephone", ""),
            "email": data.get("email", ""),
            "adresse": data.get("adresse", "")
        }
        
        # Gestion des champs spécifiques aux entreprises
        if data.get("type") == ClientType.ENTREPRISE:
            client_data["raison_sociale"] = data.get("raison_sociale", "")
            client_data["siret"] = data.get("siret", "")
        
        client = Client(**client_data)
        session.add(client)
        session.commit()
        session.refresh(client)
        return client
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

def get_all_clients():
    """Récupère tous les clients"""
    session = SessionLocal()
    try:
        clients = session.query(Client).order_by(Client.nom).all()
        return clients
    except Exception as e:
        print(f"Erreur lors de la récupération des clients: {str(e)}")
        raise
    finally:
        session.close()

def get_client(client_id):
    """Récupère un client par son ID"""
    session = SessionLocal()
    try:
        return session.query(Client).filter(Client.id == client_id).first()
    finally:
        session.close()

def update_client(client_id, data):
    """Met à jour un client existant"""
    session = SessionLocal()
    try:
        client = session.query(Client).filter(Client.id == client_id).first()
        if not client:
            return None
            
        # Mise à jour des champs de base
        client.type = data.get("type", client.type)
        client.nom = data.get("nom", client.nom)
        client.telephone = data.get("telephone", client.telephone)
        client.email = data.get("email", client.email)
        client.adresse = data.get("adresse", client.adresse)
        
        # Mise à jour des champs spécifiques aux entreprises
        if client.type == ClientType.ENTREPRISE:
            client.raison_sociale = data.get("raison_sociale", client.raison_sociale)
            client.siret = data.get("siret", client.siret)
        else:
            client.raison_sociale = None
            client.siret = None
        
        session.commit()
        session.refresh(client)
        return client
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

def delete_client(client_id):
    """Supprime un client par son ID"""
    session = SessionLocal()
    try:
        client = session.query(Client).filter(Client.id == client_id).first()
        if client:
            session.delete(client)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()
