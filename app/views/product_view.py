# app/views/product_view.py
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QDialog, QFormLayout, QDialogButtonBox, QMessageBox, 
    QHeaderView, QComboBox, QStackedWidget, QDoubleSpinBox, QSpinBox
)
from PySide6.QtCore import QTimer
from PySide6.QtCore import Qt, Signal
from app.services.product_service import (
    create_product, get_all_products, update_product, delete_product,
    get_categories, create_category, get_product
)
from app.models.category_model import UnitType
from app.i18n import t


class CategoryDialog(QDialog):
    """Popup pour ajouter une catégorie"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("add_category"))
        self.setModal(True)
        
        layout = QFormLayout(self)
        
        self.nom_input = QLineEdit()
        self.description_input = QLineEdit()
        
        layout.addRow(t("name") + ":", self.nom_input)
        layout.addRow(t("description") + ":", self.description_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_data(self):
        return {
            "nom": self.nom_input.text().strip(),
            "description": self.description_input.text().strip() or None
        }


class ProductForm(QWidget):
    """Formulaire de produit avec tous les champs"""
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QFormLayout(self)
        
        # Informations de base
        self.nom_input = QLineEdit()
        self.description_input = QLineEdit()
        
        # Sélection de la catégorie
        self.category_combo = QComboBox()
        self.refresh_categories()
        
        # Bouton pour ajouter une catégorie
        self.add_category_btn = QPushButton("+")
        self.add_category_btn.setFixedWidth(30)
        self.add_category_btn.clicked.connect(self.add_category)
        
        category_layout = QHBoxLayout()
        category_layout.addWidget(self.category_combo)
        category_layout.addWidget(self.add_category_btn)
        
        # Prix et TVA
        self.prix_achat_input = QDoubleSpinBox()
        self.prix_achat_input.setMaximum(99999999.99)
        self.prix_achat_input.setPrefix("FCFA ")
        
        self.prix_vente_input = QDoubleSpinBox()
        self.prix_vente_input.setMaximum(99999999.99)
        self.prix_vente_input.setPrefix("FCFA ")
        
        self.tva_input = QDoubleSpinBox()
        self.tva_input.setMaximum(100.0)
        self.tva_input.setSuffix("%")
        self.tva_input.setValue(20.0)
        
        # Stock et unité
        self.quantite_input = QDoubleSpinBox()
        self.quantite_input.setMaximum(999999.99)
        
        self.seuil_alerte_input = QDoubleSpinBox()
        self.seuil_alerte_input.setMaximum(999999.99)
        self.seuil_alerte_input.setValue(10.0)
        
        self.unite_combo = QComboBox()
        for unit in UnitType:
            self.unite_combo.addItem(unit.value, unit)
        
        # Ajout des champs au layout
        layout.addRow(t("name") + " *:", self.nom_input)
        layout.addRow(t("category") + " *:", category_layout)
        layout.addRow(t("description") + ":", self.description_input)
        layout.addRow(t("purchase_price") + ":", self.prix_achat_input)
        layout.addRow(t("sale_price") + " *:", self.prix_vente_input)
        layout.addRow("TVA %:", self.tva_input)
        layout.addRow(t("quantity") + ":", self.quantite_input)
        layout.addRow(t("alert_threshold") + ":", self.seuil_alerte_input)
        layout.addRow(t("unit") + " *:", self.unite_combo)
    
    def refresh_categories(self):
        """Rafraîchit la liste des catégories"""
        self.category_combo.clear()
        categories = get_categories()
        for category in categories:
            self.category_combo.addItem(category.nom, category.id)
    
    def add_category(self):
        """Ouvre une boîte de dialogue pour ajouter une catégorie"""
        dialog = CategoryDialog(self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            try:
                category = create_category(**data)
                self.refresh_categories()
                # Sélectionner la nouvelle catégorie
                index = self.category_combo.findText(category.nom)
                if index >= 0:
                    self.category_combo.setCurrentIndex(index)
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible d'ajouter la catégorie: {str(e)}")
    
    def set_data(self, product):
        """Remplit le formulaire avec les données du produit"""
        self.nom_input.setText(product.nom)
        self.description_input.setText(product.description or "")
        self.prix_achat_input.setValue(float(product.prix_achat or 0))
        self.prix_vente_input.setValue(float(product.prix_vente or 0))
        self.tva_input.setValue(float(product.tva or 20.0))
        self.quantite_input.setValue(float(product.quantite or 0))
        self.seuil_alerte_input.setValue(float(product.seuil_alerte or 10.0))
        
        # Sélectionner l'unité
        index = self.unite_combo.findData(product.unite)
        if index >= 0:
            self.unite_combo.setCurrentIndex(index)
            
        # Sélectionner la catégorie
        if hasattr(product, 'category') and product.category:
            index = self.category_combo.findText(product.category.nom)
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
    
    def get_data(self):
        """Retourne les données du formulaire sous forme de dictionnaire"""
        return {
            "nom": self.nom_input.text().strip(),
            "description": self.description_input.text().strip() or None,
            "category_id": self.category_combo.currentData(),
            "prix_achat": self.prix_achat_input.value(),
            "prix_vente": self.prix_vente_input.value(),
            "tva": self.tva_input.value(),
            "quantite": self.quantite_input.value(),
            "seuil_alerte": self.seuil_alerte_input.value(),
            "unite": self.unite_combo.currentData()
        }
    
    def validate(self):
        """Valide les données du formulaire"""
        if not self.nom_input.text().strip():
            QMessageBox.warning(self, t("error"), t("error_name_required"))
            return False
            
        if self.prix_vente_input.value() <= 0:
            QMessageBox.warning(self, t("error"), t("error_price_positive"))
            return False
            
        if not self.category_combo.currentData():
            QMessageBox.warning(self, t("error"), t("error_category_required"))
            return False
            
        return True


class ProductDialog(QDialog):
    """Popup pour ajouter ou modifier un produit"""
    def __init__(self, parent=None, product=None):
        super().__init__(parent)
        self.setWindowTitle(t("add_product") if product is None else t("edit_product"))
        self.setModal(True)
        self.product = product
        
        layout = QVBoxLayout(self)
        
        # Formulaire de produit
        self.form = ProductForm()
        layout.addWidget(self.form)
        
        # Remplir le formulaire si édition
        if product:
            self.form.set_data(product)
        
        # Boutons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def accept(self):
        """Valide le formulaire avant d'accepter"""
        if self.form.validate():
            super().accept()
    
    def get_data(self):
        """Retourne les données du formulaire"""
        return self.form.get_data()


class ProductView(QWidget):
    """Écran de gestion des produits"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle(t("title_products"))
        self.resize(1200, 700)
        
        # S'enregistrer pour les mises à jour de langue
        from app.i18n import on_language_change
        on_language_change(self.update_texts)
        
        # Variables pour le filtrage
        self.current_category_id = None
        self.search_term = ""
        
        self.setup_ui()
        self.load_products()
    
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        
        # Barre d'outils supérieure
        toolbar = QHBoxLayout()
        
        # Bouton d'ajout
        self.add_btn = QPushButton(t("add_product"))
        self.add_btn.clicked.connect(self.add_product)
        
        # Filtre par catégorie
        self.category_combo = QComboBox()
        self.category_combo.addItem(t("all_categories"), None)
        self.category_combo.currentIndexChanged.connect(self.on_category_changed)
        
        # Barre de recherche
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(t("search_product"))
        self.search_input.textChanged.connect(self.on_search_changed)
        
        # Ajout des widgets à la barre d'outils
        toolbar.addWidget(self.add_btn)
        toolbar.addStretch()
        toolbar.addWidget(QLabel(t("category") + ":"))
        toolbar.addWidget(self.category_combo, 1)
        toolbar.addWidget(QLabel(t("search") + ":"))
        toolbar.addWidget(self.search_input, 2)
        
        self.layout.addLayout(toolbar)
        
        # Tableau des produits
        self.setup_table()
        
        # Charger les catégories
        self.load_categories()
    
    def setup_table(self):
        """Configure le tableau des produits"""
        self.table = QTableWidget()
        self.table.setColumnCount(8)  # ID, Nom, Catégorie, Prix Achat, Prix Vente, Stock, Unité, Actions
        headers = [
            "ID",
            t("name"), 
            t("category"),
            t("purchase_price"), 
            t("sale_price"), 
            t("stock"),
            t("unit"),
            t("actions")
        ]
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setColumnHidden(0, True)  # Cacher l'ID
        
        # Configuration des en-têtes
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch)           # Nom
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Catégorie
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Prix Achat
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Prix Vente
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Stock
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)  # Unité
        header.setSectionResizeMode(7, QHeaderView.Fixed)             # Actions
        self.table.setColumnWidth(7, 150)  # Largeur fixe pour les actions
        
        # Activer le tri
        self.table.setSortingEnabled(True)
        
        self.layout.addWidget(self.table)
    
    def load_categories(self):
        """Charge les catégories dans le menu déroulant"""
        self.category_combo.clear()
        self.category_combo.addItem(t("all_categories"), None)
        
        categories = get_categories()
        for category in categories:
            self.category_combo.addItem(category.nom, category.id)
    
    def load_products(self):
        """Charge les produits en fonction des filtres actuels"""
        try:
            # Récupérer les produits avec les filtres
            self.products = get_all_products(
                category_id=self.current_category_id,
                search_term=self.search_term or None
            )
            self.update_table()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible de charger les produits: {str(e)}")
    
    def update_table(self):
        """Met à jour le tableau avec les produits actuels"""
        self.table.setRowCount(0)
        
        for product in self.products:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # ID (caché)
            self.table.setItem(row, 0, QTableWidgetItem(str(product.id)))
            
            # Nom
            name_item = QTableWidgetItem(product.nom)
            if product.quantite <= product.seuil_alerte:
                name_item.setBackground(Qt.yellow)
            self.table.setItem(row, 1, name_item)
            
            # Catégorie
            category_name = getattr(product.category, 'nom', '')
            self.table.setItem(row, 2, QTableWidgetItem(category_name))
            
            # Prix d'achat
            self.table.setItem(row, 3, QTableWidgetItem(f"{product.prix_achat:,.0f} FCFA"))
            
            # Prix de vente
            sale_price = product.prix_vente * (1 + product.tva / 100)  # Prix TTC
            self.table.setItem(row, 4, QTableWidgetItem(f"{sale_price:,.0f} FCFA"))
            
            # Stock
            stock_item = QTableWidgetItem(f"{product.quantite}")
            if product.quantite <= 0:
                stock_item.setForeground(Qt.red)
            elif product.quantite <= product.seuil_alerte:
                stock_item.setForeground(Qt.darkYellow)
            self.table.setItem(row, 5, stock_item)
            
            # Unité
            unit_text = getattr(product.unite, 'value', '')
            self.table.setItem(row, 6, QTableWidgetItem(unit_text))
            
            # Actions
            self.add_action_buttons(row, product)
    
    def add_action_buttons(self, row, product):
        """Ajoute les boutons d'action à une ligne du tableau"""
        from PySide6.QtGui import QIcon
        
        btn_widget = QWidget()
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(5, 5, 5, 5)
        btn_layout.setSpacing(8)
        
        # Créer les boutons avec style standard
        edit_btn = QPushButton(t("edit").capitalize())
        edit_btn.setIcon(QIcon.fromTheme("document-edit"))
        edit_btn.clicked.connect(lambda _, p=product: self.edit_product(p))
        
        delete_btn = QPushButton(t("delete").capitalize())
        delete_btn.setIcon(QIcon.fromTheme("edit-delete"))
        delete_btn.clicked.connect(lambda _, p=product: self.delete_product(p))
        
        # Ajouter les boutons au layout avec des espacements
        btn_layout.addWidget(edit_btn)
        btn_layout.addSpacing(10)  # Ajouter un espacement entre les boutons
        btn_layout.addWidget(delete_btn)
        btn_layout.addStretch()
        
        # Configurer le widget conteneur
        btn_widget.setLayout(btn_layout)
        
        # Définir le widget dans la cellule
        self.table.setCellWidget(row, 7, btn_widget)
    
    def add_product(self):
        """Ouvre la boîte de dialogue pour ajouter un produit"""
        dialog = ProductDialog(self)
        if dialog.exec() == QDialog.Accepted:
            try:
                data = dialog.get_data()
                create_product(data)
                self.load_products()
                # Si c'est une nouvelle catégorie, recharger les catégories
                self.load_categories()
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible d'ajouter le produit: {str(e)}")
    
    def edit_product(self, product):
        """Ouvre la boîte de dialogue pour modifier un produit"""
        # Charger le produit complet avec ses relations
        full_product = get_product(product.id)
        if not full_product:
            QMessageBox.warning(self, "Erreur", t("product_not_found"))
            return
            
        dialog = ProductDialog(self, full_product)
        if dialog.exec() == QDialog.Accepted:
            try:
                data = dialog.get_data()
                update_product(product.id, data)
                self.load_products()
                # Si la catégorie a changé, recharger les catégories
                if 'category_id' in data and data['category_id'] != full_product.category_id:
                    self.load_categories()
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible de mettre à jour le produit: {str(e)}")
    
    def delete_product(self, product):
        """Supprime un produit après confirmation"""
        # Demander confirmation avant suppression
        reply = QMessageBox.question(
            self,
            t("confirm"),
            t("delete_product_confirm").format(name=product.nom),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                delete_product(product.id)
                self.load_products()
                QMessageBox.information(self, t("success"), t("product_deleted_successfully"))
            except Exception as e:
                QMessageBox.critical(self, t("error"), t("error_deleting_product") + f"\n{str(e)}")

    def delete_product_confirm(self, product):
        reply = QMessageBox.question(
            self,
            t("confirmation"),
            t("delete_product_confirm", name=product.nom),
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            delete_product(product.id)
            self.load_products()

    def on_category_changed(self, index):
        """Appelé lorsque la catégorie sélectionnée change"""
        self.current_category_id = self.category_combo.currentData()
        self.load_products()

    def on_search_changed(self, text):
        """Appelé lorsque le texte de recherche change"""
        self.search_term = text.strip()
        # Utiliser un timer pour éviter de recharger à chaque frappe
        if hasattr(self, '_search_timer'):
            self._search_timer.stop()
        else:
            self._search_timer = QTimer()
            self._search_timer.setSingleShot(True)
            self._search_timer.timeout.connect(self.load_products)
        
        self._search_timer.start(300)  # Délai de 300ms
    
    def filter_products(self, text):
        """Ancienne méthode de filtrage - conservée pour compatibilité"""
        self.search_term = text.strip()
        self.load_products()

    def update_texts(self):
        """Met à jour les textes de l'interface lors d'un changement de langue"""
        self.retranslate_ui()
        
    def retranslate_ui(self):
        """Traduit tous les éléments de l'interface"""
        try:
            self.setWindowTitle(t("title_products"))
            
            if hasattr(self, 'search_input'):
                self.search_input.setPlaceholderText(t("search_products"))
                
            if hasattr(self, 'category_combo') and self.category_combo:
                if self.category_combo.count() > 0:  # Vérifier qu'il y a des éléments
                    self.category_combo.setItemText(0, t("all_categories"))
                
            if hasattr(self, 'add_button'):
                self.add_button.setText(t("add_product"))
                
            # Mettre à jour les en-têtes du tableau
            if hasattr(self, 'table'):
                headers = [
                    "ID",  # Caché
                    t("name"),
                    t("category"),
                    t("purchase_price"),
                    t("sale_price"),
                    t("quantity"),
                    t("unit"),
                    t("actions")
                ]
                self.table.setHorizontalHeaderLabels(headers)
                
                # Mettre à jour les boutons d'action
                for row in range(self.table.rowCount()):
                    widget = self.table.cellWidget(row, 7)  # Colonne des actions
                    if widget and hasattr(widget, 'layout') and widget.layout():
                        edit_btn = widget.layout().itemAt(0).widget()
                        delete_btn = widget.layout().itemAt(1).widget() if widget.layout().count() > 1 else None
                        if edit_btn:
                            edit_btn.setText(t("edit"))
                            edit_btn.setToolTip(t("edit"))
                        if delete_btn:
                            delete_btn.setText(t("delete"))
                            delete_btn.setToolTip(t("delete"))
                
                # Redimensionner les colonnes
                self.table.resizeColumnsToContents()
                
            # Mettre à jour les titres des boîtes de dialogue
            if hasattr(self, 'add_dialog') and self.add_dialog:
                self.add_dialog.setWindowTitle(t("add_product"))
                
            if hasattr(self, 'edit_dialog') and self.edit_dialog:
                self.edit_dialog.setWindowTitle(t("edit_product"))
                
        except Exception as e:
            print(f"Erreur lors de la traduction de l'interface: {str(e)}")
