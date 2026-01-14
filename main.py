import sys
from PySide6.QtWidgets import QApplication
from gui.vault_selector import VaultSelectorDialog
from gui.login import LoginWindow
from gui.vault import VaultWindow
from gui.styles import STYLESHEET
from core.database import DatabaseManager
from core.security import SecurityManager
from config import ConfigManager

def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    
    # Initialize Config Manager
    config = ConfigManager()
    
    # Step 1: Vault Selection
    vault_selector = VaultSelectorDialog(config)
    if vault_selector.exec():
        vault_path, vault_name = vault_selector.get_selected_vault()
        
        # Add to recent vaults
        config.add_recent_vault(vault_name, vault_path)
        
        # Initialize Core Systems with selected vault
        db = DatabaseManager(vault_path)
        db.connect()
        
        security = SecurityManager()
        
        # Step 2: Login
        def show_vault():
            # Login success, replace login window with vault
            login_window.close()
            vault_window = VaultWindow(db, security)
            vault_window.setWindowTitle(f"Nitowarden - {vault_name}")
            vault_window.show()
            # Keep reference to prevent GC
            main.vault_window = vault_window
        
        login_window = LoginWindow(db, security)
        login_window.login_successful.connect(show_vault)
        login_window.show()
        
        sys.exit(app.exec())
    else:
        # User cancelled vault selection
        sys.exit(0)

if __name__ == "__main__":
    main()

