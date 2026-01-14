import os
import sys

# Ensure we can import from current directory
sys.path.append(os.getcwd())

from core.database import DatabaseManager
from core.security import SecurityManager

TEST_DB = "test_nitowarden_v2.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

print("--- Starting Verification (v2: API Keys) ---")

# Setup
db = DatabaseManager(TEST_DB)
db.connect()
security = SecurityManager()

# 1. Registration Flow
print("[1] Testing Registration...")
password = "supersecretpassword"
salt = security.generate_salt()
ver_hash = security.get_verification_hash(password, salt)

db.initialize_db(ver_hash, salt)
security.set_master_key(password, salt)
print("PASS: DB Initialized")

# 2. Add Login Entry
print("[2] Testing Add Login Entry...")
enc_title = security.encrypt_data("My Bank")
enc_user = security.encrypt_data("user1")
enc_pwd = security.encrypt_data("pass123")
db.add_entry("Login", enc_title, enc_user, enc_pwd, "", "")
print("PASS: Login Entry added")

# 3. Add API Key Entry
print("[3] Testing Add API Key Entry...")
enc_title_api = security.encrypt_data("AWS Production")
enc_key_id = security.encrypt_data("AKIAEXAMPLE")
enc_key_secret = security.encrypt_data("SECRET_KEY_EXAMPLE")
db.add_entry("API Key", enc_title_api, enc_key_id, enc_key_secret, "", "")
print("PASS: API Key Entry added")

# 4. Persistence & Retrieval
print("[4] Testing Retrieval...")
entries = db.get_all_entries()

if len(entries) != 2:
    print(f"FAILED: Expected 2 entries, found {len(entries)}")
    sys.exit(1)

# Check types
# Usually order is ID DESC, so API Key should be first (index 0) if added last, or depend on ID.
# Let's find by title.
api_entry = next((e for e in entries if security.decrypt_data(e['title']) == "AWS Production"), None)
login_entry = next((e for e in entries if security.decrypt_data(e['title']) == "My Bank"), None)

if not api_entry or api_entry['type'] != 'API Key':
    print("FAILED: API Key entry type mismatch or not found")
    sys.exit(1)

if not login_entry or login_entry['type'] != 'Login':
    print("FAILED: Login entry type mismatch or not found")
    sys.exit(1)
    
print(f"PASS: Retrieved correct types (API Key: {api_entry['type']}, Login: {login_entry['type']})")

print("--- All Tests Passed ---")
os.remove(TEST_DB)
