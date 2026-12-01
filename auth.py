import os
import re
import hashlib
import hmac
import secrets
from database import connect

PBKDF2_ITERATIONS = 310_000

def _hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"

def _verify_password(password, stored):
    try:
        algorithm, iterations, salt_hex, digest_hex = stored.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
        )
        
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False

def register_user(name, email, password):
    name = name.strip()
    email = email.strip().lower()
    if len(name) < 2:
        return False, "Please enter your name."
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "Please enter a valid email address."
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."
    password_hash = _hash_password(password)
    try:
        with connect() as conn:
            conn.execute(
                "INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,'customer')",
                (name, email, password_hash)
            )
        return True, "Your account has been created."
    except Exception as exc:
        if "UNIQUE" in str(exc).upper():
            return False, "An account with that email already exists."
        return False, "Could not create the account. Please try again."

def authenticate_user(email, password):
    email = email.strip().lower()
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE email=? COLLATE NOCASE", (email,)).fetchone()
    if row and _verify_password(password, row["password_hash"]):
        return {"id": row["id"], "name": row["name"], "email": row["email"], "role": row["role"]}
    return None

def ensure_default_admin():
    # Configure these environment variables before first run to create an admin.
    email = os.getenv("SWEET_CRAFT_ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("SWEET_CRAFT_ADMIN_PASSWORD", "")
    if not email or len(password) < 12:
        return
    with connect() as conn:
        existing = conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
        if existing:
            conn.execute("UPDATE users SET role='admin' WHERE email=?", (email,))
        else:
            conn.execute(
                "INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,'admin')",
                ("Sweet Craft Admin", email, _hash_password(password))
            )

def is_admin(user):
    return bool(user and user.get("role") == "admin")

def logout_user():
    # Remove only authentication state; Streamlit session ends on browser refresh/close as usual.
    import streamlit as st
    st.session_state.user = None
    st.session_state.flash = "You have been logged out."
