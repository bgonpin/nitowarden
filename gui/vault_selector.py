from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QListWidget, QListWidgetItem, QLabel, QFileDialog,
                               QInputDialog, QMessageBox)
from PySide6.QtCore import Qt, Signal
from pathlib import Path
import os

class VaultSelectorDialog(QDialog):
    """
    Dialog for selecting or creating a vault.
    """
    vault_selected = Signal(str, str)  # (vault_path, vault_name)
    
    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config = config_manager
        self.selected_vault_path = None
        self.selected_vault_name = None
        
        self.setWindowTitle("Nitowarden - Selector de Bóveda")
        self.setFixedSize(600, 400)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("Selecciona una Bóveda")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 10px;")
        self.layout.addWidget(title)
        
        # Recent vaults list
        list_label = QLabel("Bóvedas Recientes:")
        list_label.setStyleSheet("font-size: 14px; margin-top: 10px;")
        self.layout.addWidget(list_label)
        
        self.vault_list = QListWidget()
        self.vault_list.itemDoubleClicked.connect(self.on_vault_double_clicked)
        self.layout.addWidget(self.vault_list)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.open_btn = QPushButton("Abrir Bóveda Seleccionada")
        self.open_btn.clicked.connect(self.open_selected_vault)
        self.open_btn.setEnabled(False)
        button_layout.addWidget(self.open_btn)
        
        self.browse_btn = QPushButton("Abrir Otra Bóveda...")
        self.browse_btn.clicked.connect(self.browse_vault)
        button_layout.addWidget(self.browse_btn)
        
        self.new_btn = QPushButton("Nueva Bóveda...")
        self.new_btn.clicked.connect(self.create_new_vault)
        button_layout.addWidget(self.new_btn)
        
        self.layout.addLayout(button_layout)
        
        # Remove vault button
        remove_layout = QHBoxLayout()
        remove_layout.addStretch()
        self.remove_btn = QPushButton("Eliminar de la Lista")
        self.remove_btn.clicked.connect(self.remove_selected_vault)
        self.remove_btn.setEnabled(False)
        self.remove_btn.setStyleSheet("color: #d32f2f;")
        remove_layout.addWidget(self.remove_btn)
        self.layout.addLayout(remove_layout)
        
        # Load recent vaults
        self.load_recent_vaults()
        
        # Enable selection
        self.vault_list.itemSelectionChanged.connect(self.on_selection_changed)
    
    def load_recent_vaults(self):
        """Load recent vaults into the list."""
        self.vault_list.clear()
        recent = self.config.get_recent_vaults()
        
        for vault in recent:
            # Check if file still exists
            if os.path.exists(vault['path']):
                item = QListWidgetItem(f"{vault['name']} ({vault['path']})")
                item.setData(Qt.UserRole, vault)
                self.vault_list.addItem(item)
    
    def on_selection_changed(self):
        """Enable/disable buttons based on selection."""
        has_selection = len(self.vault_list.selectedItems()) > 0
        self.open_btn.setEnabled(has_selection)
        self.remove_btn.setEnabled(has_selection)
    
    def on_vault_double_clicked(self, item):
        """Handle double-click on vault item."""
        self.open_selected_vault()
    
    def open_selected_vault(self):
        """Open the selected vault from the list."""
        selected = self.vault_list.selectedItems()
        if not selected:
            return
        
        vault_data = selected[0].data(Qt.UserRole)
        self.selected_vault_path = vault_data['path']
        self.selected_vault_name = vault_data['name']
        
        if os.path.exists(self.selected_vault_path):
            self.accept()
        else:
            QMessageBox.warning(self, "Error", 
                              f"La bóveda no existe en:\n{self.selected_vault_path}")
            self.config.remove_vault(self.selected_vault_path)
            self.load_recent_vaults()
    
    def browse_vault(self):
        """Browse for an existing vault file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Abrir Bóveda Existente",
            str(Path.home()),
            "Base de Datos (*.db);;Todos los archivos (*)"
        )
        
        if file_path:
            # Ask for a name
            vault_name = Path(file_path).stem
            name, ok = QInputDialog.getText(
                self,
                "Nombre de Bóveda",
                "Introduce un nombre para esta bóveda:",
                text=vault_name
            )
            
            if ok and name:
                self.selected_vault_path = file_path
                self.selected_vault_name = name
                self.accept()
    
    def create_new_vault(self):
        """Create a new vault."""
        # Ask for name first
        name, ok = QInputDialog.getText(
            self,
            "Nueva Bóveda",
            "Introduce un nombre para la nueva bóveda:"
        )
        
        if not ok or not name:
            return
        
        # Ask for location
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar Nueva Bóveda",
            str(Path.home() / f"{name}.db"),
            "Base de Datos (*.db)"
        )
        
        if file_path:
            # Ensure .db extension
            if not file_path.endswith('.db'):
                file_path += '.db'
            
            self.selected_vault_path = file_path
            self.selected_vault_name = name
            self.accept()
    
    def remove_selected_vault(self):
        """Remove selected vault from recent list."""
        selected = self.vault_list.selectedItems()
        if not selected:
            return
        
        vault_data = selected[0].data(Qt.UserRole)
        
        confirm = QMessageBox.question(
            self,
            "Confirmar",
            f"¿Eliminar '{vault_data['name']}' de la lista?\n\n"
            "Nota: Esto solo elimina la entrada de la lista, no borra el archivo.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            self.config.remove_vault(vault_data['path'])
            self.load_recent_vaults()
    
    def get_selected_vault(self):
        """Return selected vault path and name."""
        return self.selected_vault_path, self.selected_vault_name
