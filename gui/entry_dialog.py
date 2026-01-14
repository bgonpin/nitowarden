from PySide6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit, 
                               QDialogButtonBox, QTextEdit, QComboBox, QLabel)
from PySide6.QtGui import QRegularExpressionValidator
from PySide6.QtCore import QRegularExpression

class EntryDialog(QDialog):
    def __init__(self, parent=None, entry_data=None):
        super().__init__(parent)
        self.setWindowTitle("Detalles de Entrada")
        self.setFixedWidth(400)
        
        self.layout = QVBoxLayout(self)
        self.form_layout = QFormLayout()
        
        # Type Selector
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Inicio de Sesión", "Clave API", "Tarjeta"])
        self.type_combo.currentIndexChanged.connect(self.update_labels)
        self.form_layout.addRow("Tipo:", self.type_combo)

        # Fields
        self.title_edit = QLineEdit()
        self.username_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.url_edit = QLineEdit()
        
        # New Card Fields
        self.cvv_edit = QLineEdit()
        self.cvv_edit.setPlaceholderText("123")
        self.cvv_edit.setMaxLength(4)  # Max 4 digits
        
        self.expiry_edit = QLineEdit()
        self.expiry_edit.setPlaceholderText("MM/YY")
        self.expiry_edit.setInputMask("99/99")  # Simple mask for MM/YY

        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(100)
        
        # Labels (stored to update text later)
        self.username_label = QLabel("Usuario:")
        self.password_label = QLabel("Contraseña:")
        self.url_label = QLabel("URL:")
        self.cvv_label = QLabel("CVV:")
        self.expiry_label = QLabel("Caducidad:")
        
        self.form_layout.addRow("Título:", self.title_edit)
        self.form_layout.addRow(self.username_label, self.username_edit)
        self.form_layout.addRow(self.password_label, self.password_edit)
        self.form_layout.addRow(self.url_label, self.url_edit)
        self.form_layout.addRow(self.cvv_label, self.cvv_edit)
        self.form_layout.addRow(self.expiry_label, self.expiry_edit)
        self.form_layout.addRow("Notas:", self.notes_edit)
        
        self.layout.addLayout(self.form_layout)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        # Translate buttons
        buttons.button(QDialogButtonBox.Save).setText("Guardar")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        
        self.layout.addWidget(buttons)

        if entry_data:
            # Map legacy types to Spanish display if necessary, or assume incoming is already compatible
            # or handle legacy "Login/API Key" strings by setting them and letting UI update?
            # Ideally we want to store them in Spanish now or keep English internal key?
            # Let's switch to storing Spanish strings to keep it simple as requested "Spanish Project".
            current_type = entry_data.get('type', 'Inicio de Sesión')
            
            # Legacy mapping
            if current_type == "Login": current_type = "Inicio de Sesión"
            if current_type == "API Key": current_type = "Clave API"
            
            self.type_combo.setCurrentText(current_type)
            self.title_edit.setText(entry_data.get('title', ''))
            self.username_edit.setText(entry_data.get('username', ''))
            self.password_edit.setText(entry_data.get('password', ''))
            self.url_edit.setText(entry_data.get('url', ''))
            self.notes_edit.setText(entry_data.get('notes', ''))
            
            self.cvv_edit.setText(entry_data.get('cvv', ''))
            self.expiry_edit.setText(entry_data.get('expiry', ''))
            
        self.update_labels()

    def update_labels(self):
        type_text = self.type_combo.currentText()
        
        # Reset default state
        self.url_edit.setEchoMode(QLineEdit.Normal)
        self.cvv_edit.setVisible(False)
        self.expiry_edit.setVisible(False)
        self.cvv_label.setVisible(False)
        self.expiry_label.setVisible(False)
        self.url_edit.setVisible(True)
        self.url_label.setVisible(True)
        
        if type_text == "Clave API":
            self.username_label.setText("Nombre Clave:")
            self.password_label.setText("Clave API:")
            self.url_label.setText("Endpoint/Proyecto:")
        elif type_text == "Tarjeta":
            self.username_label.setText("Titular:")
            self.password_label.setText("Número:")
            
            # Reuse URL for bank website optionally? Yes, keep URL visible as Bank URL
            self.url_label.setText("Web Banco:")
            
            # Show Card Specifics
            self.cvv_edit.setVisible(True)
            self.expiry_edit.setVisible(True)
            self.cvv_label.setVisible(True)
            self.expiry_label.setVisible(True)
            
            # Mask CVV
            self.cvv_edit.setEchoMode(QLineEdit.Password)
        else: # Inicio de Sesión
            self.username_label.setText("Usuario:")
            self.password_label.setText("Contraseña:")
            self.url_label.setText("URL:")

    def get_data(self):
        return {
            'type': self.type_combo.currentText(),
            'title': self.title_edit.text(),
            'username': self.username_edit.text(),
            'password': self.password_edit.text(),
            'url': self.url_edit.text(),
            'notes': self.notes_edit.toPlainText(),
            'cvv': self.cvv_edit.text(),
            'expiry': self.expiry_edit.text()
        }
