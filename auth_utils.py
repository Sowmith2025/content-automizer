import json
import os
import hashlib

USER_DB = "users.json"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    if not os.path.exists(USER_DB):
        return {}
    try:
        with open(USER_DB, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}

def signup_user(email, password, name):
    users = load_users()
    if email in users:
        return False, "User already exists"
    
    users[email] = {
        "password": hash_password(password),
        "name": name
    }
    
    with open(USER_DB, "w") as f:
        json.dump(users, f, indent=4)
    return True, "User registered successfully"

def verify_user(email, password):
    users = load_users()
    if email in users:
        if users[email]["password"] == hash_password(password):
            return True, users[email]["name"]
    return False, None
