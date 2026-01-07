"""
Wizard d'installation de l'application Facturier
Ce wizard s'affiche UNIQUEMENT au premier lancement
"""

import json
import os

from PySide6.QtWidgets import (
    QWizard, QWizardPage,
    QLabel, QVBoxLayout,
    QComboBox, QLineEdit
)

from app.config.settings import BASE_DIR


# Chemin du fichier de configuration final
CONFIG_FILE = os.path.join(BASE_DIR, "app", "config", "app_config.json")


class IntroPage(QWizardPage):
    """
    Page 1 : Introduction
    """
    def __init__(self):
        super().__init__()
        self.setTitle("Bienvenue dans Facturier Pro")

        label = QLabel(
            "Cet assistant va vous aider à configurer l'application "
            "avant la première utilisation."
        )
        label.setWordWrap(True)

        layout = QVBoxLayout()
        layout.addWidget(label)
        self.setLayout(layout)


class LanguagePage(QWizardPage):
    """
    Page 2 : Choix de la langue
    """
    def __init__(self):
        super().__init__()
        self.setTitle("Langue de l'application")

        self.language_combo = QComboBox()
        self.language_combo.addItem("Français", "fr")
        self.language_combo.addItem("English", "en")

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Choisissez la langue :"))
        layout.addWidget(self.language_combo)
        self.setLayout(layout)

    def get_language(self):
        return self.language_combo.currentData()


class CompanyPage(QWizardPage):
    """
    Page 3 : Informations de l'entreprise
    """
    def __init__(self):
        super().__init__()
        self.setTitle("Informations de l'entreprise")

        self.company_name = QLineEdit()
        self.company_phone = QLineEdit()

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Nom de l'entreprise :"))
        layout.addWidget(self.company_name)
        layout.addWidget(QLabel("Téléphone :"))
        layout.addWidget(self.company_phone)

        self.setLayout(layout)

    def get_company_data(self):
        return {
            "name": self.company_name.text(),
            "phone": self.company_phone.text()
        }


class SetupWizard(QWizard):
    """
    Classe principale du wizard
    """
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Assistant de configuration")
        self.resize(500, 300)

        # Ajout des pages
        self.intro_page = IntroPage()
        self.language_page = LanguagePage()
        self.company_page = CompanyPage()

        self.addPage(self.intro_page)
        self.addPage(self.language_page)
        self.addPage(self.company_page)

        # Quand le wizard se termine
        self.finished.connect(self.save_config)

    def save_config(self):
        """
        Sauvegarde les données du wizard dans un fichier JSON
        """
        config_data = {
            "language": self.language_page.get_language(),
            "company": self.company_page.get_company_data()
        }

        # Création du dossier config si nécessaire
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)

        # Écriture du fichier JSON
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config_data, f, indent=4, ensure_ascii=False)
