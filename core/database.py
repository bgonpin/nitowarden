import sqlite3
import os
from .security import SecurityManager

class DatabaseManager:
    def __init__(self, db_path="nitowarden.db"):
        self.db_path = db_path
        self.conn = None
        self.cursor = None

    def connect(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Metadata table: stores salt and verification hash
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS meta (
                id INTEGER PRIMARY KEY,
                key TEXT,
                value BLOB
            )
        """)
        
        # Entries table: stores encrypted blobs
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT DEFAULT 'login',
                title TEXT, 
                username TEXT,
                password TEXT,
                url TEXT,
                notes TEXT,
                cvv TEXT,
                expiry TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()
        self.check_schema_updates()

    def check_schema_updates(self):
        """Migrate schema if needed (e.g. add missing columns)"""
        self.cursor.execute("PRAGMA table_info(entries)")
        columns = [row['name'] for row in self.cursor.fetchall()]
        
        if 'type' not in columns:
            print("Migrating DB: Adding 'type' column...")
            self.cursor.execute("ALTER TABLE entries ADD COLUMN type TEXT DEFAULT 'login'")
            
        if 'cvv' not in columns:
            print("Migrating DB: Adding 'cvv' column...")
            self.cursor.execute("ALTER TABLE entries ADD COLUMN cvv TEXT")
            
        if 'expiry' not in columns:
            print("Migrating DB: Adding 'expiry' column...")
            self.cursor.execute("ALTER TABLE entries ADD COLUMN expiry TEXT")
            
        self.conn.commit()

    def is_initialized(self) -> bool:
        """Check if the DB has a master password set."""
        self.cursor.execute("SELECT value FROM meta WHERE key=?", ('verification_hash',))
        return self.cursor.fetchone() is not None

    def initialize_db(self, verification_hash: bytes, salt: bytes):
        """Sets the master password verification data."""
        self.cursor.execute("INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)", ('verification_hash', verification_hash))
        self.cursor.execute("INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)", ('salt', salt))
        self.conn.commit()

    def get_meta(self, key: str) -> bytes:
        self.cursor.execute("SELECT value FROM meta WHERE key=?", (key,))
        row = self.cursor.fetchone()
        if row:
            return row['value']
        return None

    def add_entry(self, entry_type, title_enc, username_enc, password_enc, url_enc, notes_enc, cvv_enc=None, expiry_enc=None):
        self.cursor.execute("""
            INSERT INTO entries (type, title, username, password, url, notes, cvv, expiry)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (entry_type, title_enc, username_enc, password_enc, url_enc, notes_enc, cvv_enc, expiry_enc))
        self.conn.commit()
    
    def update_entry(self, entry_id, entry_type, title_enc, username_enc, password_enc, url_enc, notes_enc, cvv_enc=None, expiry_enc=None):
        self.cursor.execute("""
            UPDATE entries 
            SET type=?, title=?, username=?, password=?, url=?, notes=?, cvv=?, expiry=?
            WHERE id=?
        """, (entry_type, title_enc, username_enc, password_enc, url_enc, notes_enc, cvv_enc, expiry_enc, entry_id))
        self.conn.commit()

    def delete_entry(self, entry_id):
        self.cursor.execute("DELETE FROM entries WHERE id=?", (entry_id,))
        self.conn.commit()

    def get_all_entries(self):
        self.cursor.execute("SELECT * FROM entries ORDER BY id DESC")
        return self.cursor.fetchall()

    def close(self):
        if self.conn:
            self.conn.close()
