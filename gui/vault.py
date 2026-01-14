from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QListWidget, QListWidgetItem, QPushButton, QLabel, 
                               QSplitter, QFrame, QMessageBox, QApplication)
from PySide6.QtCore import Qt
from core.database import DatabaseManager
from core.security import SecurityManager
from .entry_dialog import EntryDialog

class VaultWindow(QMainWindow):
    def __init__(self, db_manager: DatabaseManager, security_manager: SecurityManager):
        super().__init__()
        self.db = db_manager
        self.security = security_manager
        
        self.setWindowTitle("Nitowarden - Vault")
        self.resize(1000, 700)
        
        # Central Widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # Splitter to resize sidebar vs content
        self.splitter = QSplitter(Qt.Horizontal)
        self.main_layout.addWidget(self.splitter)
        
        # --- LEFT PANEL (List of Entries) ---
        self.left_panel = QWidget()
        self.left_layout = QVBoxLayout(self.left_panel)
        self.left_layout.setContentsMargins(10, 10, 10, 10)
        
        self.add_btn = QPushButton("+ New Item")
        self.add_btn.clicked.connect(self.add_entry)
        self.left_layout.addWidget(self.add_btn)
        
        self.entry_list = QListWidget()
        self.entry_list.itemClicked.connect(self.load_entry_details)
        self.left_layout.addWidget(self.entry_list)
        
        self.splitter.addWidget(self.left_panel)
        self.splitter.setCollapsible(0, False)
        
        # --- RIGHT PANEL (Details) ---
        self.right_panel = QWidget()
        self.right_layout = QVBoxLayout(self.right_panel)
        self.right_layout.setContentsMargins(20, 20, 20, 20)
        
        self.title_label = QLabel("Select an item to view details")
        self.title_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 20px;")
        self.right_layout.addWidget(self.title_label)
        
        # Detail container (Hidden by default)
        self.detail_container = QWidget()
        self.detail_fields = {}
        form = QVBoxLayout(self.detail_container)
        form.setContentsMargins(0,0,0,0)
        
        # Add Type field, and dynamic labels
        self.detail_labels = {} # Store labels to update them
        
        fields_config = [
            ("Tipo", "type"),
            ("Usuario", "username"),
            ("Contraseña", "password"),
            ("URL", "url"),
            ("CVV", "cvv"), # New
            ("Caducidad", "expiry"), # New
            ("Notas", "notes")
        ]

        for label_text, key in fields_config:
            lbl = QLabel(label_text)
            lbl.setStyleSheet("color: #AAAAAA; font-size: 12px; margin-top: 10px;")
            val = QLabel("---")
            val.setTextInteractionFlags(Qt.TextSelectableByMouse)
            val.setStyleSheet("font-size: 16px; padding: 5px; background: #252525; border-radius: 4px;")
            form.addWidget(lbl)
            form.addWidget(val)
            self.detail_fields[key] = val
            self.detail_labels[key] = lbl
            
            if key == "password":
                copy_btn = QPushButton("Copiar")
                copy_btn.clicked.connect(self.copy_password)
                copy_btn.setFixedWidth(120)
                form.addWidget(copy_btn)

        self.right_layout.addWidget(self.detail_container)
        self.detail_container.setVisible(False)
        self.right_layout.addStretch()
        
        # Action buttons
        self.action_layout = QHBoxLayout()
        self.edit_btn = QPushButton("Editar")
        self.edit_btn.clicked.connect(self.edit_curr_entry)
        self.delete_btn = QPushButton("Borrar")
        self.delete_btn.setStyleSheet("background-color: #d32f2f;")
        self.delete_btn.clicked.connect(self.delete_curr_entry)
        
        self.action_layout.addWidget(self.edit_btn)
        self.action_layout.addWidget(self.delete_btn)
        self.action_layout.addStretch()
        
        self.detail_container.layout().addLayout(self.action_layout)

        self.splitter.addWidget(self.right_panel)
        self.splitter.setStretchFactor(1, 2)
        
        self.current_entry_id = None
        self.refresh_list()

    def refresh_list(self):
        self.entry_list.clear()
        self.detail_container.setVisible(False)
        self.title_label.setText("Selecciona un item")
        self.current_entry_id = None
        
        entries = self.db.get_all_entries()
        for entry in entries:
            try:
                # Decrypt title for listing
                title = self.security.decrypt_data(entry['title'])
                item = QListWidgetItem(title)
                item.setData(Qt.UserRole, entry['id'])
                self.entry_list.addItem(item)
            except Exception as e:
                print(f"Failed to decrypt entry {entry['id']}: {e}")

    def load_entry_details(self, item):
        entry_id = item.data(Qt.UserRole)
        self.current_entry_id = entry_id
        
        entries = self.db.get_all_entries() 
        entry = next((e for e in entries if e['id'] == entry_id), None)
        
        if entry:
            
            self.detail_container.setVisible(True)
            self.title_label.setText(self.security.decrypt_data(entry['title']))
            
            # Type translation/legacy handling
            entry_type = entry['type'] if 'type' in entry.keys() else 'Inicio de Sesión'
            if entry_type == "Login": entry_type = "Inicio de Sesión"
            if entry_type == "API Key": entry_type = "Clave API"
            
            self.detail_fields['type'].setText(entry_type)
            
            self.detail_fields['username'].setText(self.security.decrypt_data(entry['username']))
            self.detail_fields['url'].setText(self.security.decrypt_data(entry['url']))
            self.detail_fields['notes'].setText(self.security.decrypt_data(entry['notes']))
            
            # New fields (handle missing keys gracefully for old entries)
            cvv = ""
            expiry = ""
            if 'cvv' in entry.keys() and entry['cvv']:
                 cvv = self.security.decrypt_data(entry['cvv'])
            if 'expiry' in entry.keys() and entry['expiry']:
                 expiry = self.security.decrypt_data(entry['expiry'])
                 
            self.detail_fields['cvv'].setText(cvv)
            self.detail_fields['expiry'].setText(expiry)

            raw_pass = self.security.decrypt_data(entry['password'])
            self.detail_fields['password'].setText(raw_pass)
            self.detail_fields['password'].setProperty("raw_value", raw_pass)
            
            # Default Visibility
            self.detail_labels['cvv'].setVisible(False)
            self.detail_fields['cvv'].setVisible(False)
            self.detail_labels['expiry'].setVisible(False)
            self.detail_fields['expiry'].setVisible(False)
            
            # Update labels based on type
            if entry_type == "Clave API":
                self.detail_labels['username'].setText("Nombre Clave")
                self.detail_labels['password'].setText("Clave API")
                self.detail_labels['url'].setText("Endpoint/Proyecto")
            elif entry_type == "Tarjeta":
                self.detail_labels['username'].setText("Titular")
                self.detail_labels['password'].setText("Número")
                self.detail_labels['url'].setText("Web Banco")
                
                # Show extended fields
                self.detail_labels['cvv'].setVisible(True)
                self.detail_fields['cvv'].setVisible(True)
                self.detail_labels['expiry'].setVisible(True)
                self.detail_fields['expiry'].setVisible(True)
                
            else: # Inicio de Sesión
                self.detail_labels['username'].setText("Usuario")
                self.detail_labels['password'].setText("Contraseña")
                self.detail_labels['url'].setText("URL")

    def copy_password(self):
        pass_val = self.detail_fields['password'].property("raw_value")
        if pass_val:
            cb = QApplication.clipboard()
            cb.setText(pass_val)

    def add_entry(self):
        dialog = EntryDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            try:
                enc_title = self.security.encrypt_data(data['title'] or "")
                enc_user = self.security.encrypt_data(data['username'] or "")
                enc_pass = self.security.encrypt_data(data['password'] or "")
                enc_url = self.security.encrypt_data(data['url'] or "")
                enc_notes = self.security.encrypt_data(data['notes'] or "")
                # Always encrypt, even if empty - database expects encrypted strings
                enc_cvv = self.security.encrypt_data(data.get('cvv', '') or "")
                enc_expiry = self.security.encrypt_data(data.get('expiry', '') or "")
                
                self.db.add_entry(data['type'], enc_title, enc_user, enc_pass, enc_url, enc_notes, enc_cvv, enc_expiry)
                self.refresh_list()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Cifrado fallido: {str(e)}")

    def edit_curr_entry(self):
        if not self.current_entry_id:
            return

        data = {
            'type': self.detail_fields['type'].text(),
            'title': self.title_label.text(),
            'username': self.detail_fields['username'].text(),
            'password': self.detail_fields['password'].property("raw_value"),
            'url': self.detail_fields['url'].text(),
            'notes': self.detail_fields['notes'].text(),
            'cvv': self.detail_fields['cvv'].text(),
            'expiry': self.detail_fields['expiry'].text()
        }
        
        dialog = EntryDialog(self, entry_data=data)
        if dialog.exec():
            new_data = dialog.get_data()
            try:
                # Always encrypt, even if empty
                enc_cvv = self.security.encrypt_data(new_data.get('cvv', '') or "")
                enc_expiry = self.security.encrypt_data(new_data.get('expiry', '') or "")
                
                self.db.update_entry(
                    self.current_entry_id,
                    new_data['type'],
                    self.security.encrypt_data(new_data['title'] or ""),
                    self.security.encrypt_data(new_data['username'] or ""),
                    self.security.encrypt_data(new_data['password'] or ""),
                    self.security.encrypt_data(new_data['url'] or ""),
                    self.security.encrypt_data(new_data['notes'] or ""),
                    enc_cvv,
                    enc_expiry
                )
                self.refresh_list()
            except Exception as e:
                 QMessageBox.critical(self, "Error", f"Actualización fallida: {str(e)}")

    def delete_curr_entry(self):
        if not self.current_entry_id:
            return
            
        confirm = QMessageBox.question(self, "Confirmar Borrado", 
                                     "¿Estás seguro de que quieres borrar esta entrada?", 
                                     QMessageBox.Yes | QMessageBox.No)
        
        if confirm == QMessageBox.Yes:
            self.db.delete_entry(self.current_entry_id)
            self.refresh_list()
