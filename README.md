# CryptoVault – Encryption & Decryption Tool

A full-stack, production-grade cryptographic application built with **Flask + MySQL**.

---

## Features

| Feature | Details |
|---|---|
| Algorithms | AES-128/192/256, DES, RSA-2048, SHA-256 |
| Key Management | Generate, store (wrapped at rest), retrieve |
| Text Encryption | Encrypt/decrypt any text |
| File Encryption | Encrypt/decrypt up to 16 MB files |
| Hybrid Encryption | RSA wraps ephemeral AES key for files |
| Auth | JWT-based, bcrypt passwords, token revocation |
| Web UI | Dark cyberpunk dashboard (no framework needed) |
| REST API | 12 endpoints, full JSON |

---

## Tech Stack

- **Backend**: Python 3.11+ / Flask 3
- **Database**: MySQL 8+
- **Crypto**: PyCryptodome (AES/DES/RSA) + hashlib (SHA-256)
- **Auth**: Flask-JWT-Extended + Flask-Bcrypt
- **Frontend**: Vanilla HTML/CSS/JS (served by Flask)

---

## Quick Start

### 1. Clone & install dependencies

```bash
git clone <repo>
cd crypto_tool
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure MySQL

```bash
mysql -u root -p < database/schema.sql
```

### 3. Create environment file

```bash
cp .env.example .env
# Edit .env with your MySQL credentials and secrets
```

### 4. Run the application

```bash
python main.py
# Open http://localhost:5000
```

---

## Project Structure

```
crypto_tool/
├── main.py                         # Flask app factory & entry point
├── requirements.txt
├── .env.example
├── API_EXAMPLES.md                 # cURL examples & API reference
│
├── database/
│   └── schema.sql                  # MySQL DDL (5 tables)
│
├── config/
│   ├── __init__.py
│   └── database.py                 # PyMySQL connection helper
│
├── app/
│   ├── __init__.py
│   ├── controllers/                # HTTP layer (request/response)
│   │   ├── auth_controller.py
│   │   ├── encrypt_controller.py
│   │   ├── decrypt_controller.py
│   │   ├── key_controller.py
│   │   └── data_controller.py
│   │
│   ├── services/                   # Business logic
│   │   ├── auth_service.py         # Register / authenticate
│   │   ├── encryption_service.py   # AES, DES, RSA, SHA-256 primitives
│   │   ├── key_service.py          # Key generation + wrapping
│   │   └── crypto_service.py       # Orchestrate encrypt/decrypt + DB persist
│   │
│   ├── models/                     # DB access layer
│   │   ├── user.py
│   │   ├── key.py
│   │   └── data.py
│   │
│   └── routes/
│       └── __init__.py             # Blueprint registration
│
└── templates/
    └── index.html                  # Full SPA web UI
```

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DB_HOST` | MySQL host | localhost |
| `DB_PORT` | MySQL port | 3306 |
| `DB_USER` | MySQL user | root |
| `DB_PASSWORD` | MySQL password | — |
| `DB_NAME` | Database name | crypto_tool |
| `SECRET_KEY` | Flask secret | — |
| `JWT_SECRET_KEY` | JWT signing secret | — |
| `KEY_WRAP_SECRET` | Key-at-rest encryption passphrase | — |
| `MAX_CONTENT_LENGTH` | Max upload size (bytes) | 16777216 |

---

## Security Architecture

```
User Password  ──► bcrypt(cost=12) ──► password_hash (DB)

AES/DES key    ──► AES-256-CBC(KEY_WRAP_SECRET) ──► wrapped_key (DB)
RSA private key ──► AES-256-CBC(KEY_WRAP_SECRET) ──► wrapped_key (DB)

JWT tokens     ──► HMAC-SHA256(JWT_SECRET_KEY)
               ──► revocation via DB blocklist on logout

File encryption ──► Hybrid:
                    ephemeral AES-256 key encrypts file bytes
                    RSA-2048-OAEP encrypts the ephemeral key
```

---

## API Overview

```
POST   /api/auth/register
POST   /api/auth/login
POST   /api/auth/logout

POST   /api/keys/generate
GET    /api/keys
GET    /api/keys/{id}

POST   /api/encrypt/text
POST   /api/encrypt/file

POST   /api/decrypt/text
POST   /api/decrypt/file

GET    /api/data
GET    /api/data/{id}
```

See **API_EXAMPLES.md** for full request/response samples and cURL commands.

---

## Supported Algorithms

| Algorithm | Type | Key Size | Mode | Notes |
|---|---|---|---|---|
| AES-256 | Symmetric | 256-bit | CBC | Recommended |
| AES-192 | Symmetric | 192-bit | CBC | |
| AES-128 | Symmetric | 128-bit | CBC | |
| DES | Symmetric | 64-bit | CBC | Legacy |
| RSA-2048 | Asymmetric | 2048-bit | OAEP | Text & hybrid file |
| SHA-256 | Hash | — | — | One-way, not decryptable |
