from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QPushButton, QSizePolicy, QSpacerItem,
    QLabel, QToolButton, QMenu
)
from PySide6.QtCore import Qt, Signal, QSize, QEvent
from PySide6.QtGui import QIcon, QPixmap, QAction, QFontDatabase, QFont
from app.i18n import t

class NavBar(QWidget):
    # Signaux
    home_clicked = Signal()
    products_clicked = Signal()
    clients_clicked = Signal()
    invoices_clicked = Signal()
    reports_clicked = Signal()
    settings_clicked = Signal()
    logout_clicked = Signal()
    language_changed = Signal(str)
    
    # Dictionnaire des langues disponibles
    LANGUAGES = {
        'fr': 'Français',
        'en': 'English',
        'es': 'Español'
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        from app.i18n import on_language_change
        on_language_change(self.retranslate_ui)
        self.setup_ui()
        self.setup_connections()
        self.setStyleSheet("""
            QWidget {
                background-color: #1F2937;
                color: #F9FAFB;
                font-weight: 500;
                font-size: 14px;
            }
            QPushButton {
                background: transparent;
                border: none;
                border-radius: 4px;
                padding: 10px 16px;
                color: #E5E7EB;
                text-align: left;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            QPushButton:hover {
                background-color: #374151;
                color: #FFFFFF;
            }
            QPushButton:pressed {
                background-color: #4B5563;
            }
            QPushButton#active {
                background-color: #10B981;
                color: white;
                font-weight: 600;
            }
            QLabel#username {
                color: #9CA3AF;
                padding: 0 16px;
            }
            QLabel#app_logo {
                font-size: 18px;
                font-weight: 700;
                color: #10B981;
                padding: 0 20px 0 10px;
            }
            
            /* Style pour le bouton de langue */
            QToolButton {
                background: transparent;
                border: none;
                border-radius: 4px;
                padding: 8px;
                margin: 0 5px;
            }
            
            QToolButton:hover {
                background-color: #374151;
            }
            
            QToolButton::menu-indicator {
                image: none;
                width: 0;
            }
        """)

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Logo de l'application
        self.logo_label = QLabel("FACTURIER PRO")
        self.logo_label.setObjectName("app_logo")
        layout.addWidget(self.logo_label)

        # Boutons de navigation
        self.home_btn = self.create_nav_button("Accueil", "home")
        self.products_btn = self.create_nav_button("Produits", "package")
        self.clients_btn = self.create_nav_button("Clients", "users")
        self.invoices_btn = self.create_nav_button("Factures", "file-invoice")
        self.reports_btn = self.create_nav_button("Rapports", "chart-bar")
        self.settings_btn = self.create_nav_button("Paramètres", "cog")

        # Espaceur pour pousser les éléments vers la droite
        spacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        
        # Bouton de langue
        self.language_btn = self.create_language_button()
        
        # Utilisateur et déconnexion
        self.username_label = QLabel("Admin")
        self.username_label.setObjectName("username")
        
        self.logout_btn = self.create_nav_button("Déconnexion", "sign-out-alt")
        self.logout_btn.setObjectName("logout_btn")
        
        # Ajout des widgets au layout
        layout.addWidget(self.home_btn)
        layout.addWidget(self.products_btn)
        layout.addWidget(self.clients_btn)
        layout.addWidget(self.invoices_btn)
        layout.addWidget(self.reports_btn)
        layout.addWidget(self.settings_btn)
        
        layout.addItem(spacer)
        layout.addWidget(self.language_btn)
        layout.addWidget(self.username_label)
        layout.addWidget(self.logout_btn)

    def create_nav_button(self, text, icon_name):
        # Utilisation d'un QLabel pour l'icône et le texte
        btn = QPushButton()
        btn.setText(f" {text}")
        btn.setIcon(self.load_icon(icon_name))
        btn.setIconSize(QSize(16, 16))
        btn.setCursor(Qt.PointingHandCursor)
        btn.setObjectName(text.lower())
        return btn

    def create_language_button(self):
        """Crée le bouton de sélection de langue avec un menu déroulant"""
        btn = QToolButton()
        
        # Utiliser une icône de texte (comme Chrome) au lieu d'une image
        btn.setFont(QFont('Arial', 10, QFont.Bold))
        btn.setText('🌐')  # Emoji de globe
        btn.setIconSize(QSize(20, 20))
        btn.setToolTip(t("change_language"))
        btn.setCursor(Qt.PointingHandCursor)
        
        # Créer le menu déroulant
        menu = QMenu(btn)
        
        # Ajouter les options de langue
        for lang_code, lang_name in self.LANGUAGES.items():
            action = QAction(lang_name, self)
            action.setData(lang_code)
            action.triggered.connect(self.on_language_selected)
            menu.addAction(action)
        
        btn.setMenu(menu)
        btn.setPopupMode(QToolButton.InstantPopup)
        
        return btn
        
    def on_language_selected(self):
        """Gère la sélection d'une langue"""
        action = self.sender()
        if action and hasattr(action, 'data'):
            self.language_changed.emit(action.data())
        
    def load_icon(self, name):
        """Charge une icône par son nom"""
        # Pour l'instant, on retourne une icône vide
        # Vous pouvez ajouter vos propres icônes plus tard
        return QIcon()
        
    def retranslate_ui(self):
        """Met à jour les textes de l'interface utilisateur"""
        try:
            # Mettre à jour les textes des boutons
            self.home_btn.setText(f" {t('home')}")
            self.products_btn.setText(f" {t('products')}")
            self.clients_btn.setText(f" {t('clients')}")
            self.invoices_btn.setText(f" {t('invoices')}")
            self.reports_btn.setText(f" {t('reports')}")
            self.settings_btn.setText(f" {t('settings')}")
            self.logout_btn.setText(f" {t('logout')}")
            
            # Mettre à jour le tooltip du bouton de langue
            if hasattr(self, 'language_btn'):
                self.language_btn.setToolTip(t("change_language"))
                
                # Mettre à jour le texte du menu de langue
                menu = self.language_btn.menu()
                if menu:
                    for action in menu.actions():
                        lang_code = action.data()
                        if lang_code in self.LANGUAGES:
                            action.setText(self.LANGUAGES[lang_code])
                            
            # Mettre à jour le texte du label du nom d'utilisateur si nécessaire
            if hasattr(self, 'username_label'):
                # Conserver le nom d'utilisateur actuel
                current_username = self.username_label.text()
                if current_username == "Admin" or current_username == "Administrateur":
                    self.username_label.setText(t("admin"))
                    
        except Exception as e:
            print(f"Erreur lors de la traduction de la barre de navigation: {e}")

    def setup_connections(self):
        self.home_btn.clicked.connect(self.home_clicked.emit)
        self.products_btn.clicked.connect(self.products_clicked.emit)
        self.clients_btn.clicked.connect(self.clients_clicked.emit)
        self.invoices_btn.clicked.connect(self.invoices_clicked.emit)
        self.reports_btn.clicked.connect(self.reports_clicked.emit)
        self.settings_btn.clicked.connect(self.settings_clicked.emit)
        self.logout_btn.clicked.connect(self.logout_clicked.emit)

    def set_active_button(self, button_name):
        # Réinitialiser tous les boutons
        for btn in self.findChildren(QPushButton):
            if btn.objectName() != "logout_btn":
                btn.setProperty("class", "")
                btn.style().unpolish(btn)
                btn.style().polish(btn)
        
        # Activer le bouton sélectionné
        button = getattr(self, f"{button_name}_btn", None)
        if button:
            button.setProperty("class", "active")
            button.style().unpolish(button)
            button.style().polish(button)
