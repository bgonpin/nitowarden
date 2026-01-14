from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QLineEdit, 
                               QPushButton, QMessageBox, QHBoxLayout, QFrame)
from PySide6.QtCore import Signal, Qt
from core.database import DatabaseManager
from core.security import SecurityManager

class LoginWindow(QWidget):
    # Signals to notify Main App about successful authentication
    login_successful = Signal()
    
    def __init__(self, db_manager: DatabaseManager, security_manager: SecurityManager):
        super().__init__()
        self.db = db_manager
        self.security = security_manager
        
        self.setWindowTitle("Nitowarden - Iniciar Sesión")
        self.setFixedSize(400, 500)
        
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(40, 40, 40, 40)
        self.layout.setSpacing(20)
        self.setLayout(self.layout)
        
        # Logo/Title
        title_label = QLabel("Nitowarden")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #175DDC; margin-bottom: 20px;")
        self.layout.addWidget(title_label)

        # Status text
        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.status_label)

        # Inputs
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Contraseña Maestra")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.layout.addWidget(self.password_input)
        
        self.password_confirm = QLineEdit() # Only for registration
        self.password_confirm.setPlaceholderText("Confirmar Contraseña")
        self.password_confirm.setEchoMode(QLineEdit.Password)
        self.password_confirm.setVisible(False)
        self.layout.addWidget(self.password_confirm)

        # Buttons
        self.action_btn = QPushButton("Desbloquear")
        self.action_btn.setCursor(Qt.PointingHandCursor)
        self.action_btn.clicked.connect(self.handle_action)
        self.layout.addWidget(self.action_btn)

        # Initial State Check
        self.check_initialization()

    def check_initialization(self):
        if self.db.is_initialized():
            self.mode = "login"
            self.status_label.setText("Bloqueado")
            self.action_btn.setText("Desbloquear")
            self.password_confirm.setVisible(False)
        else:
            self.mode = "register"
            self.status_label.setText("¡Bienvenido! Crea tu Bóveda.")
            self.action_btn.setText("Crear Bóveda")
            self.password_confirm.setVisible(True)

    def handle_action(self):
        password = self.password_input.text()
        
        if not password:
            QMessageBox.warning(self, "Error", "La contraseña no puede estar vacía.")
            return

        if self.mode == "register":
            confirm = self.password_confirm.text()
            if password != confirm:
                QMessageBox.warning(self, "Error", "Las contraseñas no coinciden.")
                return
            
            # Create new vault
            salt = self.security.generate_salt()
            # Verify hash is what we use to check correctness later without storing the key
            verification_hash = self.security.get_verification_hash(password, salt)
            
            self.db.initialize_db(verification_hash, salt)
            
            # Set the key in memory
            self.security.set_master_key(password, salt)
            
            QMessageBox.information(self, "Éxito", "¡Bóveda creada correctamente!")
            self.login_successful.emit()

        elif self.mode == "login":
            # Retrieve salt and verification hash
            salt = self.db.get_meta("salt")
            stored_hash = self.db.get_meta("verification_hash")
            
            if not salt or not stored_hash:
                QMessageBox.critical(self, "Error", "Base de datos corrupta. Faltan metadatos.")
                return

            if self.security.verify_password(password, stored_hash, salt):
                # Correct password
                self.security.set_master_key(password, salt)
                self.login_successful.emit()
            else:
                QMessageBox.warning(self, "Error", "Contraseña Incorrecta.")
                self.password_input.clear()
