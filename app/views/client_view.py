from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QMessageBox, QDialog, QFormLayout, 
    QLineEdit, QDialogButtonBox, QHeaderView, QComboBox, QStackedWidget,
    QStyle, QStyleOption
)
from PySide6.QtCore import Qt, QSize, QTimer
from app.services.client_service import create_client, get_all_clients, update_client, delete_client
from app.i18n import t
from app.models.client import ClientType


class EmailValidator:
    @staticmethod
    def is_valid(email):
        if not email:
            return True
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

class NumericValidator:
    def __call__(self, text):
        if not text:
            return True
        return text.isdigit()

class ClientForm(QWidget):
    """Formulaire de base pour les clients"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QFormLayout(self)
        
        # Champs communs
        self.name_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Ex: 771234567")
        self.phone_input.textChanged.connect(self.validate_phone)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("exemple@domaine.com")
        self.email_input.textChanged.connect(self.validate_email)
        
        self.adresse_input = QLineEdit()
        
        # Validation visuelle
        self.phone_valid = True
        self.email_valid = True
        
        self.layout.addRow(t("name") + " *:", self.name_input)
        self.layout.addRow(t("phone") + ":", self.phone_input)
        self.layout.addRow(t("email") + ":", self.email_input)
        self.layout.addRow(t("address") + ":", self.adresse_input)
    
    def validate_phone(self, text):
        if not text:
            self.phone_valid = True
            self.phone_input.setStyleSheet("")
            return True
            
        if text.isdigit():
            self.phone_valid = True
            self.phone_input.setStyleSheet("")
            return True
        else:
            self.phone_valid = False
            self.phone_input.setStyleSheet("border: 1px solid red;")
            return False
    
    def validate_email(self, text):
        if not text:
            self.email_valid = True
            self.email_input.setStyleSheet("")
            return True
            
        if EmailValidator.is_valid(text):
            self.email_valid = True
            self.email_input.setStyleSheet("")
            return True
        else:
            self.email_valid = False
            self.email_input.setStyleSheet("border: 1px solid red;")
            return False
            
    def is_valid(self):
        return self.phone_valid and self.email_valid
    
    def get_data(self):
        return {
            "nom": self.name_input.text().strip(),
            "telephone": self.phone_input.text().strip(),
            "email": self.email_input.text().strip(),
            "adresse": self.adresse_input.text().strip()
        }
    
    def set_data(self, client):
        self.name_input.setText(client.nom or "")
        self.phone_input.setText(client.telephone or "")
        self.email_input.setText(client.email or "")
        self.adresse_input.setText(client.adresse or "")


class EntrepriseForm(ClientForm):
    """Formulaire spécifique pour les entreprises"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.raison_sociale_input = QLineEdit()
        self.siret_input = QLineEdit()
        
        self.layout.insertRow(1, t("company_name") + " *:", self.raison_sociale_input)
        self.layout.addRow("SIRET:", self.siret_input)
    
    def get_data(self):
        data = super().get_data()
        data.update({
            "raison_sociale": self.raison_sociale_input.text().strip(),
            "siret": self.siret_input.text().strip()
        })
        return data
    
    def set_data(self, client):
        super().set_data(client)
        self.raison_sociale_input.setText(client.raison_sociale or "")
        self.siret_input.setText(client.siret or "")


class ClientDialog(QDialog):
    """Popup pour Ajouter ou Modifier un client"""

    def __init__(self, parent=None, client=None):
        super().__init__(parent)
        self.setWindowTitle(t("add_client") if client is None else t("edit"))
        self.setModal(True)
        self.client = client
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout(self)
        
        # Sélecteur de type de client
        self.type_combo = QComboBox()
        self.type_combo.addItem(t("individual"), ClientType.PARTICULIER)
        self.type_combo.addItem(t("company"), ClientType.ENTREPRISE)
        
        # Stack pour les différents formulaires
        self.forms_stack = QStackedWidget()
        
        # Formulaire pour les particuliers
        self.particulier_form = ClientForm()
        self.forms_stack.addWidget(self.particulier_form)
        
        # Formulaire pour les entreprises
        self.entreprise_form = EntrepriseForm()
        self.forms_stack.addWidget(self.entreprise_form)
        
        # Connexion du changement de type
        self.type_combo.currentIndexChanged.connect(self.on_type_changed)
        
        # Remplir les champs si édition
        if client:
            self.type_combo.setCurrentText(t("company") if client.type == ClientType.ENTREPRISE else t("individual"))
            if client.type == ClientType.ENTREPRISE:
                self.entreprise_form.set_data(client)
            else:
                self.particulier_form.set_data(client)
        else:
            self.type_combo.setCurrentIndex(0)
        
        # Ajout des widgets au layout
        form_layout = QFormLayout()
        form_layout.addRow(t("client_type") + ":", self.type_combo)
        
        layout.addLayout(form_layout)
        layout.addWidget(self.forms_stack)
        
        # Boutons Ok / Annuler
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def on_type_changed(self, index):
        self.forms_stack.setCurrentIndex(index)
    
    def validate(self):
        """Valide le formulaire avant soumission"""
        # Valider le formulaire actif seulement
        current_form = self.forms_stack.currentWidget()
        data = current_form.get_data()
        
        # Vérifier le nom
        if not data.get("nom"):
            QMessageBox.warning(self, t("error"), t("name_required"))
            return False
            
        # Valider les champs spécifiques au formulaire
        if not current_form.is_valid():
            QMessageBox.warning(self, t("error"), t("invalid_fields"))
            return False
            
        # Si on arrive ici, tout est valide, on accepte le dialogue
        self.accept()
        return True
    
    def get_data(self):
        """Retourne les données du formulaire"""
        current_form = self.forms_stack.currentWidget()
        data = current_form.get_data()
        data["type"] = self.type_combo.currentData()
        return data


class ClientView(QWidget):
    """Écran de gestion des clients"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(t("title_clients"))
        self.resize(1200, 700)
        
        # S'enregistrer pour les mises à jour de langue
        from app.i18n import on_language_change
        on_language_change(self.update_texts)
        
        # Initialisation des variables
        self.search_term = ""
        self.current_client_type = None
        
        # Configuration de l'interface
        self.setup_ui()
        
        # Charger les clients
        self.load_clients()

    def setup_ui(self):
        """Configure l'interface utilisateur"""
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        
        # Barre d'outils supérieure
        toolbar = QHBoxLayout()
        
        # Bouton d'ajout
        self.add_btn = QPushButton(t("add_client"))
        self.add_btn.clicked.connect(self.add_client_popup)
        
        # Filtre par type de client
        self.type_combo = QComboBox()
        self.type_combo.addItem(t("all_types"), None)
        self.type_combo.addItem(t("individual"), ClientType.PARTICULIER)
        self.type_combo.addItem(t("company"), ClientType.ENTREPRISE)
        self.type_combo.currentIndexChanged.connect(self.on_type_changed)
        
        # Barre de recherche
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(t("search_client"))
        self.search_input.textChanged.connect(self.on_search_changed)
        
        # Ajout des widgets à la barre d'outils
        toolbar.addWidget(self.add_btn)
        toolbar.addStretch()
        toolbar.addWidget(QLabel(t("type") + ":"))
        toolbar.addWidget(self.type_combo, 1)
        toolbar.addWidget(QLabel(t("search") + ":"))
        toolbar.addWidget(self.search_input, 2)
        
        self.layout.addLayout(toolbar)
        
        # Tableau des clients
        self.setup_table()
        
        # Barre de statut
        status_bar = QHBoxLayout()
        self.status_label = QLabel()
        status_bar.addWidget(self.status_label)
        status_bar.addStretch()
        
        self.layout.addLayout(status_bar)
        
        # Mettre à jour le statut initial
        QTimer.singleShot(0, self.update_status)

    def setup_table(self):
        """Configure le tableau des clients"""
        self.table = QTableWidget()
        self.table.setColumnCount(6)  # ID, Type, Nom, Téléphone, Email, Actions
        
        # Configuration des en-têtes
        headers = [
            "ID",  # Caché
            t("type"),
            t("name"),
            t("phone"),
            t("email"),
            t("actions")
        ]
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setColumnHidden(0, True)  # Cacher l'ID
        
        # Configuration des en-têtes
        header = self.table.horizontalHeader()
        
        # Sauvegarder les largeurs actuelles avant de les modifier
        current_widths = [self.table.columnWidth(i) for i in range(self.table.columnCount())] if hasattr(self, '_column_widths') else None
        
        # Définir les modes de redimensionnement
        header.setSectionResizeMode(0, QHeaderView.Fixed)  # ID (caché)
        header.setSectionResizeMode(1, QHeaderView.Interactive)  # Type
        header.setSectionResizeMode(2, QHeaderView.Interactive)  # Nom
        header.setSectionResizeMode(3, QHeaderView.Interactive)  # Téléphone
        header.setSectionResizeMode(4, QHeaderView.Stretch)  # Email (s'étire pour remplir l'espace)
        header.setSectionResizeMode(5, QHeaderView.Fixed)  # Actions
        
        # Définir les largeurs des colonnes
        if current_widths and len(current_widths) == self.table.columnCount():
            # Restaurer les largeurs précédentes si elles existent
            for i, width in enumerate(current_widths):
                if i != 4:  # Ne pas restaurer la largeur de la colonne Email (qui utilise Stretch)
                    self.table.setColumnWidth(i, width)
        else:
            # Largeurs par défaut si pas de largeurs sauvegardées
            self.table.setColumnWidth(0, 0)  # ID caché
            self.table.setColumnWidth(1, 100)  # Type
            self.table.setColumnWidth(2, 200)  # Nom
            self.table.setColumnWidth(3, 120)  # Téléphone
            self.table.setColumnWidth(5, 150)  # Actions
        
        # Sauvegarder les largeurs actuelles
        self._column_widths = [self.table.columnWidth(i) for i in range(self.table.columnCount())]
        
        # Activer le tri
        self.table.setSortingEnabled(True)
        
        # Style pour correspondre à la vue des produits
        self.table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                gridline-color: #f0f0f0;
                selection-background-color: #e3f2fd;
                selection-color: #000000;
                font-size: 13px;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #e0e0e0;
                font-weight: bold;
                color: #333333;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid rgba(0, 0, 0, 0.05);
            }
            QPushButton {
                border: 1px solid #d0d0d0;
                border-radius: 4px;
                padding: 3px 8px;
                background-color: #f8f8f8;
                min-width: 70px;
            }
            QPushButton:hover {
                background-color: #e8e8e8;
            }
            QPushButton:pressed {
                background-color: #e0e0e0;
            }
        """)
        
        # Ajouter le tableau au layout principal
        self.layout.addWidget(self.table)
        
        # Charger les clients
        self.load_clients()

    
    def add_action_buttons(self, row, client):
        """Ajoute les boutons d'action à une ligne du tableau"""
        from PySide6.QtGui import QIcon
        from PySide6.QtCore import QSize
        
        btn_widget = QWidget()
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(5, 5, 5, 5)
        btn_layout.setSpacing(8)
        
        # Créer les boutons avec style standard
        edit_btn = QPushButton(t("edit").capitalize())
        edit_btn.setIcon(QIcon.fromTheme("document-edit"))
        edit_btn.clicked.connect(lambda _, c=client: self.edit_client(c))
        
        delete_btn = QPushButton(t("delete").capitalize())
        delete_btn.setIcon(QIcon.fromTheme("edit-delete"))
        delete_btn.clicked.connect(lambda _, c=client: self.delete_client(c))
        
        # Ajouter les boutons au layout avec des espacements
        btn_layout.addWidget(edit_btn)
        btn_layout.addSpacing(10)  # Ajouter un espacement entre les boutons
        btn_layout.addWidget(delete_btn)
        btn_layout.addStretch()
        
        # Configurer le widget conteneur
        btn_widget.setLayout(btn_layout)
        
        # Définir le widget dans la cellule
        self.table.setCellWidget(row, 5, btn_widget)

    # Filtre dynamique
    def update_status(self):
        """Met à jour la barre de statut avec le nombre de clients"""
        if not hasattr(self, 'status_label') or not self.status_label:
            return
            
        count = self.table.rowCount()
        self.status_label.setText(t("clients_found").format(count=count) if count > 0 else t("no_clients_found"))

    def on_search_changed(self, text):
        """Appelé lorsque le texte de recherche change"""
        self.search_term = text.strip()
        # Utiliser un timer pour éviter de recharger à chaque frappe
        if hasattr(self, '_search_timer'):
            self._search_timer.stop()
        else:
            self._search_timer = QTimer()
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_clients)
        
        self._search_timer.start(300)  # Délai de 300ms

    def on_type_changed(self, index):
        """Appelé lorsque le type de client sélectionné change"""
        self.current_client_type = self.type_combo.currentData()
        self.load_clients()

    def load_clients(self):
        """Charge les clients dans le tableau avec filtrage et tri"""
        try:
            # Désactiver le tri pendant le chargement
            was_sorting_enabled = self.table.isSortingEnabled()
            self.table.setSortingEnabled(False)
            
            # Sauvegarder la sélection et la position de défilement
            current_row = self.table.currentRow()
            scroll_pos = self.table.verticalScrollBar().value()
            
            # Vider le tableau
            self.table.setRowCount(0)
            
            # Récupérer les clients
            clients = get_all_clients()
            
            # Filtrer par type si spécifié
            if self.current_client_type is not None:
                clients = [c for c in clients if c.type == self.current_client_type]
            
            # Filtrer par terme de recherche si fourni
            if hasattr(self, 'search_term') and self.search_term:
                search_term = self.search_term.lower()
                clients = [
                    c for c in clients 
                    if (search_term in (c.nom or "").lower()) or 
                       (hasattr(c, 'raison_sociale') and c.raison_sociale and 
                        search_term in c.raison_sociale.lower()) or
                       (c.telephone and search_term in c.telephone) or
                       (c.email and search_term in (c.email or "").lower()) or
                       (hasattr(c, 'adresse') and c.adresse and search_term in (c.adresse or "").lower())
                ]
            
            # Trier les clients par nom (le tri par colonne sera géré par QTableWidget)
            clients.sort(key=lambda x: (x.raison_sociale or x.nom or "").lower())
            
            # Ajouter les clients au tableau
            for client in clients:
                row = self.table.rowCount()
                self.table.insertRow(row)
                
                # ID (caché)
                id_item = QTableWidgetItem(str(client.id))
                id_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(row, 0, id_item)
                
                # Type
                type_text = t("company") if client.type == ClientType.ENTREPRISE else t("individual")
                type_item = QTableWidgetItem(type_text)
                type_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                type_item.setData(Qt.UserRole, client)  # Stocker l'objet client pour un accès facile
                self.table.setItem(row, 1, type_item)
                
                # Nom / Raison sociale
                name = client.raison_sociale if (hasattr(client, 'raison_sociale') and client.raison_sociale) else client.nom
                name_item = QTableWidgetItem(name or "")
                name_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(row, 2, name_item)
                
                # Téléphone
                phone_item = QTableWidgetItem(client.telephone or "")
                phone_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(row, 3, phone_item)
                
                # Email
                email_item = QTableWidgetItem(client.email or "")
                email_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(row, 4, email_item)
                
                # Actions
                self.add_action_buttons(row, client)
            
            # Restaurer la sélection et la position de défilement
            if 0 <= current_row < self.table.rowCount():
                self.table.selectRow(min(current_row, self.table.rowCount() - 1))
            self.table.verticalScrollBar().setValue(scroll_pos)
            
            # Activer le tri sur les colonnes
            self.table.setSortingEnabled(True)
            
            # Mettre à jour le statut
            self.update_status()
            
        except Exception as e:
            print(f"Erreur lors du chargement des clients : {str(e)}")
            QMessageBox.critical(self, t("error"), t("error_loading_clients"))

    def add_client_popup(self):
        """Affiche la boîte de dialogue pour ajouter un nouveau client"""
        dialog = ClientDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                client_data = dialog.get_data()
                # Créer un dictionnaire avec les données du client
                client_dict = {
                    'nom': client_data.get('nom'),
                    'telephone': client_data.get('telephone'),
                    'email': client_data.get('email'),
                    'type': client_data.get('type'),
                    'adresse': client_data.get('adresse'),
                    'raison_sociale': client_data.get('raison_sociale'),
                    'siret': client_data.get('siret')
                }
                # Appeler create_client avec le dictionnaire de données
                create_client(client_dict)
                self.load_clients()
                QMessageBox.information(self, t("success"), t("client_added_successfully"))
            except Exception as e:
                QMessageBox.critical(self, t("error"), f"{t('error_adding_client')}: {str(e)}")

    def edit_client(self, client):
        """Affiche la boîte de dialogue pour modifier un client existant"""
        dialog = ClientDialog(self, client)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                client_data = dialog.get_data()
                # Créer un dictionnaire avec les données mises à jour
                update_data = {
                    'nom': client_data.get('nom'),
                    'telephone': client_data.get('telephone'),
                    'email': client_data.get('email'),
                    'type': client_data.get('type'),
                    'adresse': client_data.get('adresse'),
                    'raison_sociale': client_data.get('raison_sociale'),
                    'siret': client_data.get('siret')
                }
                update_client(client_id=client.id, data=update_data)
                self.load_clients()
                QMessageBox.information(self, t("success"), t("client_updated_successfully"))
            except Exception as e:
                QMessageBox.critical(self, t("error"), f"{t('error_updating_client')}: {str(e)}")

    def delete_client(self, client):
        """Supprime un client après confirmation"""
        # Récupérer le nom du client pour le message de confirmation
        client_name = client.raison_sociale if hasattr(client, 'raison_sociale') and client.raison_sociale else client.nom
        
        reply = QMessageBox.question(
            self,
            t("confirm_deletion"),
            t("confirm_delete_client").format(name=client_name or t("this_client")),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Sauvegarder l'état du tri et les largeurs des colonnes avant la suppression
                sort_section = self.table.horizontalHeader().sortIndicatorSection()
                sort_order = self.table.horizontalHeader().sortIndicatorOrder()
                column_widths = [self.table.columnWidth(i) for i in range(self.table.columnCount())]
                
                # Tenter de supprimer le client
                delete_client(client.id)
                
                # Mettre à jour l'interface
                self.load_clients()
                
                # Restaurer les largeurs des colonnes
                for i, width in enumerate(column_widths):
                    if i < self.table.columnCount() and width > 10:
                        self.table.setColumnWidth(i, width)
                
                # Restaurer le tri
                self.table.horizontalHeader().setSortIndicator(sort_section, sort_order)
                
                QMessageBox.information(self, t("success"), t("client_deleted_successfully"))
                
            except Exception as e:
                QMessageBox.critical(self, t("error"), t("error_deleting_client") + f"\n{str(e)}")
            
            # Mettre à jour les en-têtes après le chargement des clients
            headers = [
                "ID",  # Caché
                t("type"),
                t("name"),
                t("phone"),
                t("email"),
                t("actions")
            ]
            self.table.setHorizontalHeaderLabels(headers)
        
            # Mettre à jour les tooltips des boutons
            for row in range(self.table.rowCount()):
                widget = self.table.cellWidget(row, 5)  # 5 est l'index de la colonne Actions
                if widget and hasattr(widget, 'layout') and widget.layout():
                    edit_btn = widget.layout().itemAt(0).widget()
                    delete_btn = widget.layout().itemAt(1).widget() if widget.layout().count() > 1 else None
                    if edit_btn:
                        edit_btn.setText(t("edit"))
                        edit_btn.setToolTip(t("edit"))
                    if delete_btn:
                        delete_btn.setText(t("delete"))
                        delete_btn.setToolTip(t("delete"))

    def update_texts(self):
        """Met à jour les textes de l'interface lors d'un changement de langue"""
        self.retranslate_ui()

    def add_client_popup(self):
        """Affiche la boîte de dialogue pour ajouter un nouveau client"""
        dialog = ClientDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                client_data = dialog.get_data()
                # Créer un dictionnaire avec les données du client
                client_dict = {
                    'nom': client_data.get('nom'),
                    'telephone': client_data.get('telephone'),
                    'email': client_data.get('email'),
                    'type': client_data.get('type'),
                    'adresse': client_data.get('adresse'),
                    'raison_sociale': client_data.get('raison_sociale'),
                    'siret': client_data.get('siret')
                }
                # Appeler create_client avec le dictionnaire de données
                create_client(client_dict)
                self.load_clients()
                QMessageBox.information(self, t("success"), t("client_added_successfully"))
            except Exception as e:
                QMessageBox.critical(self, t("error"), f"{t('error_adding_client')}: {str(e)}")

    def edit_client(self, client):
        """Affiche la boîte de dialogue pour modifier un client existant"""
        dialog = ClientDialog(self, client)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                client_data = dialog.get_data()
                # Créer un dictionnaire avec les données mises à jour
                update_data = {
                    'nom': client_data.get('nom'),
                    'telephone': client_data.get('telephone'),
                    'email': client_data.get('email'),
                    'type': client_data.get('type'),
                    'adresse': client_data.get('adresse'),
                    'raison_sociale': client_data.get('raison_sociale'),
                    'siret': client_data.get('siret')
                }
                update_client(client_id=client.id, data=update_data)
                self.load_clients()
                QMessageBox.information(self, t("success"), t("client_updated_successfully"))
            except Exception as e:
                QMessageBox.critical(self, t("error"), f"{t('error_updating_client')}: {str(e)}")

    def delete_client(self, client):
        """Supprime un client après confirmation"""
        # Récupérer le nom du client pour le message de confirmation
        client_name = client.raison_sociale if hasattr(client, 'raison_sociale') and client.raison_sociale else client.nom
        
        reply = QMessageBox.question(
            self,
            t("confirm_deletion"),
            t("confirm_delete_client").format(name=client_name or t("this_client")),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Sauvegarder l'état du tri et les largeurs des colonnes avant la suppression
                sort_section = self.table.horizontalHeader().sortIndicatorSection()
                sort_order = self.table.horizontalHeader().sortIndicatorOrder()
                column_widths = [self.table.columnWidth(i) for i in range(self.table.columnCount())]
                
                # Tenter de supprimer le client
                delete_client(client.id)
                
                # Mettre à jour l'interface
                self.load_clients()
                
                # Restaurer les largeurs des colonnes
                for i, width in enumerate(column_widths):
                    if i < self.table.columnCount() and width > 10:
                        self.table.setColumnWidth(i, width)
                
                # Restaurer le tri
                self.table.horizontalHeader().setSortIndicator(sort_section, sort_order)
                
                QMessageBox.information(self, t("success"), t("client_deleted_successfully"))
                
            except Exception as e:
                QMessageBox.critical(self, t("error"), t("error_deleting_client") + f"\n{str(e)}")
            
            # Mettre à jour les en-têtes après le chargement des clients
            headers = [
                "ID",  # Caché
                t("type"),
                t("name"),
                t("phone"),
                t("email"),
                t("actions")
            ]
            self.table.setHorizontalHeaderLabels(headers)
        
            # Mettre à jour les tooltips des boutons
            for row in range(self.table.rowCount()):
                widget = self.table.cellWidget(row, 5)  # 5 est l'index de la colonne Actions
                if widget and hasattr(widget, 'layout') and widget.layout():
                    edit_btn = widget.layout().itemAt(0).widget()
                    delete_btn = widget.layout().itemAt(1).widget() if widget.layout().count() > 1 else None
                    if edit_btn:
                        edit_btn.setText(t("edit"))
                        edit_btn.setToolTip(t("edit"))
                    if delete_btn:
                        delete_btn.setText(t("delete"))
                        delete_btn.setToolTip(t("delete"))

    def update_texts(self):
        """Met à jour les textes de l'interface lors d'un changement de langue"""
        self.retranslate_ui()
        
    def retranslate_ui(self):
        """Traduit tous les éléments de l'interface"""
        try:
            # Sauvegarder les largeurs de colonnes actuelles
            current_widths = []
            if hasattr(self, 'table'):
                current_widths = [self.table.columnWidth(i) for i in range(self.table.columnCount())]
            
            # Mettre à jour le titre de la fenêtre
            self.setWindowTitle(t("title_clients"))
            
            # Mettre à jour la barre de recherche
            if hasattr(self, 'search_input'):
                self.search_input.setPlaceholderText(t("search_placeholder"))
            
            # Mettre à jour le filtre par type de client
            if hasattr(self, 'type_filter_combo'):
                self.type_filter_combo.blockSignals(True)  # Éviter les signaux pendant la mise à jour
                for i, text in enumerate([t("all_clients"), t("individual"), t("company")]):
                    if i < self.type_filter_combo.count():
                        self.type_filter_combo.setItemText(i, text)
                self.type_filter_combo.blockSignals(False)
            
            # Mettre à jour le bouton d'ajout
            if hasattr(self, 'add_btn'):  # Utiliser add_btn au lieu de add_button
                self.add_btn.setText(t("add_client"))
            
            # Mettre à jour les libellés dans la barre d'outils
            if hasattr(self, 'type_combo'):
                self.type_combo.setItemText(0, t("all_types"))
                self.type_combo.setItemText(1, t("individual"))
                self.type_combo.setItemText(2, t("company"))
            
            # Mettre à jour les en-têtes du tableau
            if hasattr(self, 'table'):
                headers = [
                    "ID",  # Caché
                    t("type"),
                    t("name"),
                    t("phone"),
                    t("email"),
                    t("actions")
                ]
                self.table.setHorizontalHeaderLabels(headers)
                
                # Mettre à jour les boutons d'action
                for row in range(self.table.rowCount()):
                    widget = self.table.cellWidget(row, 5)  # Colonne des actions
                    if widget and hasattr(widget, 'layout') and widget.layout():
                        edit_btn = widget.layout().itemAt(0).widget()
                        delete_btn = widget.layout().itemAt(1).widget() if widget.layout().count() > 1 else None
                        if edit_btn:
                            edit_btn.setText(t("edit"))
                            edit_btn.setToolTip(t("edit"))
                        if delete_btn:
                            delete_btn.setText(t("delete"))
                            delete_btn.setToolTip(t("delete"))
                
                # Restaurer les largeurs de colonnes
                if current_widths and len(current_widths) == self.table.columnCount():
                    for i, width in enumerate(current_widths):
                        if i < self.table.columnCount() and i != 4:  # Ne pas modifier la colonne Email (Stretch)
                            self.table.setColumnWidth(i, width)
                
                # Forcer la mise à jour de l'affichage
                self.table.viewport().update()
            
            # Mettre à jour la barre de statut
            if hasattr(self, 'status_label'):
                self.update_status()
                
            # Mettre à jour les tooltips des en-têtes de colonnes
            if hasattr(self, 'table') and hasattr(self.table, 'horizontalHeader'):
                for i in range(self.table.columnCount()):
                    if i == 0:  # ID
                        self.table.horizontalHeaderItem(i).setToolTip(t("id_tooltip"))
                    elif i == 1:  # Type
                        self.table.horizontalHeaderItem(i).setToolTip(t("type_tooltip"))
                    elif i == 2:  # Nom
                        self.table.horizontalHeaderItem(i).setToolTip(t("name_tooltip"))
                    elif i == 3:  # Téléphone
                        self.table.horizontalHeaderItem(i).setToolTip(t("phone_tooltip"))
                    elif i == 4:  # Email
                        self.table.horizontalHeaderItem(i).setToolTip(t("email_tooltip"))
                    elif i == 5:  # Actions
                        self.table.horizontalHeaderItem(i).setToolTip(t("actions_tooltip"))
                        
        except Exception as e:
            print(f"Erreur lors de la traduction de l'interface: {str(e)}")
