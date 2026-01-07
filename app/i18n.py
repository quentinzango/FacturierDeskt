# app/i18n.py

# Dictionnaire des traductions
translations = {
    "fr": {
        "title_clients": "Liste des clients",
        "add_client": "Ajouter un client",
        "edit": "Modifier",
        "delete": "Supprimer",
        "name": "Nom",
        "phone": "Téléphone",
        "email": "Email",
        "address": "Adresse",
        "client_type": "Type de client",
        "individual": "Particulier",
        "company": "Entreprise",
        "company_name": "Raison sociale",
        "siret": "SIRET",
        "error_name_required": "Le nom est obligatoire.",
        "company_name_required": "La raison sociale est obligatoire pour une entreprise.",
        "confirm": "Confirmation",
        "client_not_found": "Client introuvable.",
        "confirm_delete": "Voulez-vous supprimer le client {name} ?",
        "prev_page": "Précédent",
        "next_page": "Suivant",
        "search_placeholder": "Rechercher un client...",
        "title_products": "Gestion des produits",
        "add_product": "Ajouter un produit",
        "edit_product": "Modifier le produit",
        "delete_product": "Supprimer le produit",
        "search_product": "Rechercher un produit...",
        "reference": "Référence",
        "description": "Description",
        "category": "Catégorie",
        "add_category": "Ajouter une catégorie",
        "all_categories": "Toutes les catégories",
        "purchase_price": "Prix d'achat",
        "sale_price": "Prix de vente",
        "stock": "Stock",
        "alert_threshold": "Seuil d'alerte",
        "unit": "Unité",
        "actions": "Actions",
        "search": "Rechercher",
        "error_reference_required": "La référence est obligatoire.",
        "error_price_positive": "Le prix doit être supérieur à zéro.",
        "product_not_found": "Produit non trouvé.",
        "delete_product_confirm": "Êtes-vous sûr de vouloir supprimer le produit \"{name}\" ?",
        "error_creating_product": "Erreur lors de la création du produit.",
        "error_updating_product": "Erreur lors de la mise à jour du produit.",
        "error_deleting_product": "Erreur lors de la suppression du produit.",
        "error_loading_products": "Erreur lors du chargement des produits.",
        "error_loading_categories": "Erreur lors du chargement des catégories.",
        "error_creating_category": "Erreur lors de la création de la catégorie.",
        "error_category_name_required": "Le nom de la catégorie est obligatoire.",
        "confirm_delete_category": "Êtes-vous sûr de vouloir supprimer cette catégorie ?",
        "error_stock_negative": "La quantité en stock ne peut pas être négative.",
        "warning_low_stock": "Stock faible pour le produit {name}",
        "out_of_stock": "Rupture de stock pour {name}",
        "success": "Succès",
        "product_deleted_successfully": "Le produit a été supprimé avec succès.",
        "confirmation": "Confirmation",
        "home": "Accueil",
        "products": "Produits",
        "clients": "Clients",
        "invoices": "Factures",
        "reports": "Rapports",
        "settings": "Paramètres",
        "logout": "Déconnexion",
        "change_language": "Changer la langue",
        "admin": "Administrateur"
    },
    "en": {
        "title_clients": "Client List",
        "add_client": "Add Client",
        "edit": "Edit",
        "delete": "Delete",
        "name": "Name",
        "phone": "Phone",
        "email": "Email",
        "address": "Address",
        "client_type": "Client Type",
        "individual": "Individual",
        "company": "Company",
        "company_name": "Company Name",
        "siret": "SIRET",
        "error_name_required": "Name is required.",
        "company_name_required": "Company name is required for a company.",
        "confirm": "Confirmation",
        "client_not_found": "Client not found.",
        "confirm_delete": "Do you want to delete client {name}?",
        "prev_page": "Previous",
        "next_page": "Next",
        "search_placeholder": "Search for a client...",
        "title_products": "Product Management",
        "add_product": "Add Product",
        "edit_product": "Edit Product",
        "delete_product": "Delete Product",
        "search_product": "Search for a product...",
        "reference": "Reference",
        "description": "Description",
        "category": "Category",
        "add_category": "Add Category",
        "all_categories": "All Categories",
        "purchase_price": "Purchase Price",
        "sale_price": "Selling Price",
        "stock": "Stock",
        "alert_threshold": "Alert Threshold",
        "unit": "Unit",
        "actions": "Actions",
        "search": "Search",
        "error_reference_required": "Reference is required.",
        "error_price_positive": "Price must be greater than zero.",
        "product_not_found": "Product not found.",
        "delete_product_confirm": "Are you sure you want to delete the product \"{name}\"?",
        "error_creating_product": "Error creating product.",
        "error_updating_product": "Error updating product.",
        "error_deleting_product": "Error deleting product.",
        "error_loading_products": "Error loading products.",
        "error_loading_categories": "Error loading categories.",
        "error_creating_category": "Error creating category.",
        "error_category_name_required": "Category name is required.",
        "confirm_delete_category": "Are you sure you want to delete this category?",
        "error_stock_negative": "Stock quantity cannot be negative.",
        "warning_low_stock": "Low stock for {name}",
        "out_of_stock": "Out of stock for {name}",
        "success": "Success",
        "product_deleted_successfully": "Product has been deleted successfully.",
        "confirmation": "Confirmation",
        "home": "Home",
        "products": "Products",
        "clients": "Clients",
        "invoices": "Invoices",
        "reports": "Reports",
        "settings": "Settings",
        "logout": "Logout",
        "change_language": "Change language",
        "admin": "Admin"
    }
}

# 🔹 Langue courante
current_language = "fr"

# 🔹 Liste des callbacks pour mettre à jour les vues
update_callbacks = []

def on_language_change(callback):
    """Enregistre une fonction de rappel pour les changements de langue"""
    if callback not in update_callbacks:
        update_callbacks.append(callback)

def set_current_language(lang):
    """Change la langue et notifie tous les observateurs"""
    global current_language
    if lang != current_language and lang in translations:
        current_language = lang
        for callback in update_callbacks:
            try:
                callback()
            except Exception as e:
                print(f"Erreur lors de la mise à jour de la langue: {e}")

def t(key, **kwargs):
    """Retourne la traduction de la clé pour la langue courante"""
    text = translations.get(current_language, {}).get(key, key)
    if kwargs:
        text = text.format(**kwargs)
    return text
