import json
import os
from pathlib import Path
from typing import List, Dict, Optional

class ConfigManager:
    """
    Manages application configuration including recent vaults.
    """
    def __init__(self):
        # Determine config directory based on OS
        if os.name == 'nt':  # Windows
            config_dir = Path(os.getenv('APPDATA')) / 'nitowarden'
        else:  # Linux/Mac
            config_dir = Path.home() / '.config' / 'nitowarden'
        
        config_dir.mkdir(parents=True, exist_ok=True)
        self.config_file = config_dir / 'config.json'
        self.config = self.load_config()
    
    def load_config(self) -> dict:
        """Load configuration from file, or create default if not exists."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return self._default_config()
        return self._default_config()
    
    def _default_config(self) -> dict:
        """Return default configuration."""
        return {
            "recent_vaults": [],
            "last_vault": None
        }
    
    def save_config(self):
        """Save current configuration to file."""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving config: {e}")
    
    def add_recent_vault(self, name: str, path: str):
        """Add a vault to recent list, avoiding duplicates."""
        # Remove if already exists (to move to top)
        self.config['recent_vaults'] = [
            v for v in self.config['recent_vaults'] 
            if v['path'] != path
        ]
        
        # Add to beginning
        self.config['recent_vaults'].insert(0, {
            'name': name,
            'path': path
        })
        
        # Keep only last 10
        self.config['recent_vaults'] = self.config['recent_vaults'][:10]
        
        # Update last vault
        self.config['last_vault'] = path
        
        self.save_config()
    
    def get_recent_vaults(self) -> List[Dict[str, str]]:
        """Get list of recent vaults."""
        return self.config.get('recent_vaults', [])
    
    def get_last_vault(self) -> Optional[str]:
        """Get path of last used vault."""
        return self.config.get('last_vault')
    
    def remove_vault(self, path: str):
        """Remove a vault from recent list."""
        self.config['recent_vaults'] = [
            v for v in self.config['recent_vaults'] 
            if v['path'] != path
        ]
        
        if self.config.get('last_vault') == path:
            self.config['last_vault'] = None
        
        self.save_config()
