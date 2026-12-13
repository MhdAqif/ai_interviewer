import hashlib
import hmac
import os
import re
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

# Load local environment variables before API keys are requested.
from dotenv import load_dotenv
from pypdf import PdfReader
import streamlit as st

load_dotenv()

AUTH_DATABASE = Path(__file__).with_name("accounts.sqlite3")
PASSWORD_HASH_ITERATIONS = 310_000


# Normalize an email address and reject malformed account identifiers.
def _normalize_account_email(email):
    normalized = email.strip().casefold() if isinstance(email, str) else ""
    if len(normalized) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
        raise ValueError("Enter a valid email address.")
    return normalized


# Create an account with a salted password hash in the local SQLite database.
def create_account(name, email, password, database_path=AUTH_DATABASE):
    clean_name = name.strip() if isinstance(name, str) else ""
    normalized_email = _normalize_account_email(email)
    if not clean_name or len(clean_name) > 80:
        raise ValueError("Enter a name between 1 and 80 characters.")
    if not isinstance(password, str) or not 8 <= len(password) <= 128:
        raise ValueError("Use a password between 8 and 128 characters.")
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    try:
        with closing(sqlite3.connect(database_path)) as connection, connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS accounts ("
                "email TEXT PRIMARY KEY, name TEXT NOT NULL, "
                "salt BLOB NOT NULL, password_hash BLOB NOT NULL)"
            )
            connection.execute(
                "INSERT INTO accounts (email, name, salt, password_hash) VALUES (?, ?, ?, ?)",
                (normalized_email, clean_name, salt, password_hash),
            )
    except sqlite3.IntegrityError as error:
        raise ValueError("An account with this email already exists.") from error
    return clean_name, normalized_email


# Verify the submitted password and return the stored name and email on success.
def authenticate_user(email, password, database_path=AUTH_DATABASE):
    try:
        normalized_email = _normalize_account_email(email)
    except ValueError:
        return None
    if not isinstance(password, str) or not 1 <= len(password) <= 128:
        return None
    with closing(sqlite3.connect(database_path)) as connection, connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS accounts ("
            "email TEXT PRIMARY KEY, name TEXT NOT NULL, "
            "salt BLOB NOT NULL, password_hash BLOB NOT NULL)"
        )
        account = connection.execute(
            "SELECT name, email, salt, password_hash FROM accounts WHERE email = ?",
            (normalized_email,),
        ).fetchone()
    salt = account[2] if account else b"\0" * 16
    expected_hash = account[3] if account else b"\0" * 32
    submitted_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    if account is None or not hmac.compare_digest(submitted_hash, expected_hash):
        return None
    return account[0], account[1]


# Read one secret key from the environment or Streamlit deployment secrets.
def get_key(name):
    # Check the normal environment first, then Streamlit secrets.
    value = os.getenv(name)
    if value:
        return value
    try:
        value = st.secrets[name]
    except Exception:
        value = None
    if not value:
        raise Exception(
            f"A required API key is missing. Open your .env file, add {name}, and restart the app."
        )
    return value


# Open an in-memory PDF, extract its text, and validate it for AI use.
def read_resume(uploaded_file):
    # Match the PDF by name even though Streamlit also applies the type filter.
    file_name = getattr(uploaded_file, "name", "")
    if not file_name.lower().endswith(".pdf"):
        raise Exception("That file is not a PDF. Please upload your resume as a .pdf file.")
    try:
        reader = PdfReader(uploaded_file)
        if reader.is_encrypted:
            raise Exception("encrypted")
        text = "\n\n".join(page.extract_text() or "" for page in reader.pages).strip()
    except Exception:
        raise Exception(
            "I couldn't open this PDF. It may be damaged or password-protected. Please try another file."
        )
    if len(text) < 100:
        raise Exception(
            "I couldn't find any text in this PDF. It may be a scanned picture. "
            "Please upload a PDF where you can select and copy the text."
        )
    return text[:6000]


# Collapse whitespace and enforce a character limit for user-controlled text.
def clean_one_line(text, max_length):
    # Line breaks and repeated spaces could interfere with prompts and avatar instructions.
    if text is None:
        return ""
    one_line = " ".join(str(text).split())
    return one_line[:max_length]
