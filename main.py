import sys
import os
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QStackedWidget, QVBoxLayout,
    QWidget, QSizePolicy
)
from PySide6.QtGui import QAction, QIcon

from app.views.components.navbar import NavBar

from app.views.wizard.setup_wizard import SetupWizard
from app.views.client_view import ClientView
from app.views.product_view import ProductView
from app.config.settings import BASE_DIR
from app.i18n import set_current_language, t

CONFIG_FILE = os.path.join(BASE_DIR, "app", "config", "app_config.json")


class MainWindow(QMainWindow):
    """
    Fenêtre principale avec navigation complète
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Facturier Pro")
        self.setMinimumSize(1024, 600)
        
        # Widget central et layout principal
        central_widget = QWidget()
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        self.setCentralWidget(central_widget)
        
        # Barre de navigation personnalisée
        self.navbar = NavBar()
        self.main_layout.addWidget(self.navbar)
        
        # Conteneur pour le contenu
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(20, 20, 20, 20)
        
        # Stack pour la navigation entre les vues
        self.stack = QStackedWidget()
        self.content_layout.addWidget(self.stack)
        self.main_layout.addWidget(self.content_widget, 1)  # Le 1 permet au contenu de prendre tout l'espace restant

        # 🔹 Vues
        self.client_view = ClientView()
        self.product_view = ProductView()

        self.stack.addWidget(self.client_view)   # index 0
        self.stack.addWidget(self.product_view)  # index 1

        # 🔹 Connexions de la navbar
        self.setup_navbar_connections()
        
        # Désactiver la barre de menu native
        self.setMenuBar(None)

    def show_home(self):
        """Affiche la page d'accueil"""
        self.navbar.set_active_button("home")
        self.setWindowTitle(f"Facturier Pro - {t('home')}")
        
    def show_clients(self):
        """Affiche la vue des clients"""
        self.stack.setCurrentWidget(self.client_view)
        self.navbar.set_active_button("clients")
        self.setWindowTitle(f"Facturier Pro - {t('clients')}")
        
    def show_products(self):
        """Affiche la vue des produits"""
        self.stack.setCurrentWidget(self.product_view)
        self.navbar.set_active_button("products")
        self.setWindowTitle(f"Facturier Pro - {t('products')}")
        
    def show_invoices(self):
        """Affiche la vue des factures"""
        self.navbar.set_active_button("invoices")
        self.setWindowTitle(f"Facturier Pro - {t('invoices')}")
        # À implémenter : créer une vue des factures
        
    def show_reports(self):
        """Affiche la vue des rapports"""
        self.navbar.set_active_button("reports")
        self.setWindowTitle(f"Facturier Pro - {t('reports')}")
        # À implémenter : créer une vue des rapports
        
    def show_settings(self):
        """Affiche la vue des paramètres"""
        self.navbar.set_active_button("settings")
        self.setWindowTitle(f"Facturier Pro - {t('settings')}")
        # À implémenter : créer une vue des paramètres
        
    def logout(self):
        """Gère la déconnexion de l'utilisateur"""
        # À implémenter : logique de déconnexion
        print("Déconnexion...")
        # QApplication.quit()  # Décommenter pour quitter l'application
        
    def show_about(self):
        """Affiche la boîte de dialogue À propos"""
        from PySide6.QtWidgets import QMessageBox
        
        about_text = """
        <h3>Facturier Pro</h3>
        <p>Version 1.0.0</p>
        <p>Application de gestion de facturation professionnelle</p>
        <p>© 2025 Tous droits réservés</p>
        """
        
        msg = QMessageBox()
        msg.setWindowTitle("À propos")
        msg.setText(about_text)
        msg.setIcon(QMessageBox.Information)
        msg.exec()
        
    # La méthode init_menu a été supprimée car la barre de menu n'est plus utilisée

    def setup_navbar_connections(self):
        """Connecte les signaux de la barre de navigation"""
        self.navbar.clients_clicked.connect(self.show_clients)
        self.navbar.products_clicked.connect(self.show_products)
        self.navbar.home_clicked.connect(self.show_home)
        self.navbar.invoices_clicked.connect(self.show_invoices)
        self.navbar.reports_clicked.connect(self.show_reports)
        self.navbar.settings_clicked.connect(self.show_settings)
        self.navbar.logout_clicked.connect(self.logout)
        
        # Connecter le changement de langue
        self.navbar.language_changed.connect(self.change_language)
        
        # Définir la vue active par défaut
        self.navbar.set_active_button("clients")
        self.show_clients()

    def change_language(self, lang):
        """Change la langue de l'application"""
        set_current_language(lang)
        
        # Mettre à jour la barre de navigation
        if hasattr(self, 'navbar'):
            self.navbar.retranslate_ui()
        
        # Rafraîchir les vues actives
        current_widget = self.stack.currentWidget()
        if current_widget == self.client_view:
            self.show_clients()
            self.setWindowTitle(f"Facturier Pro - {t('clients')}")
        elif current_widget == self.product_view:
            self.show_products()
            self.setWindowTitle(f"Facturier Pro - {t('products')}")
        else:
            self.show_home()
            self.setWindowTitle(f"Facturier Pro - {t('home')}")
            
        # Forcer la mise à jour de l'interface
        QApplication.processEvents()


def load_style():
    """Charge et retourne le contenu du fichier de style"""
    style_path = os.path.join(BASE_DIR, "app", "styles", "style.qss")
    try:
        with open(style_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"Erreur lors du chargement du style : {e}")
        return ""


def main():
    app = QApplication(sys.argv)
    
    # Appliquer le style global
    app.setStyleSheet(load_style())
    
    # Vérifier si la base de données existe
    db_path = os.path.join(BASE_DIR, "app.db")
    if not os.path.exists(db_path):
        # Lancer l'assistant de configuration
        wizard = SetupWizard()
        if wizard.exec() != QDialog.Accepted:
            return  # L'utilisateur a annulé la configuration
    
    # Charger la langue par défaut
    set_current_language("fr")  # Ou récupérer la langue sauvegardée
    
    # Créer et afficher la fenêtre principale
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
