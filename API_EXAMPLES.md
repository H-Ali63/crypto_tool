# CryptoVault – API Reference & Examples
Base URL: `http://localhost:5000`

---

## Authentication

### Register
```
POST /api/auth/register
Content-Type: application/json

{
  "username": "alice",
  "email": "alice@example.com",
  "password": "secure123"
}

Response 201:
{
  "message": "User registered successfully.",
  "user": { "user_id": 1, "username": "alice", "email": "alice@example.com" }
}
```

### Login
```
POST /api/auth/login
Content-Type: application/json

{ "username": "alice", "password": "secure123" }

Response 200:
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "user": { "user_id": 1, "username": "alice" }
}
```

### Logout
```
POST /api/auth/logout
Authorization: Bearer <token>

Response 200:
{ "message": "Logged out successfully." }
```

---

## Key Management

### Generate Key
```
POST /api/keys/generate
Authorization: Bearer <token>
Content-Type: application/json

{ "algorithm": "AES-256", "key_name": "My AES Key" }

Response 201:
{
  "message": "Key generated.",
  "key": { "key_id": 1, "algorithm": "AES-256", "key_type": "symmetric" }
}
```

Supported algorithms: `AES-128`, `AES-192`, `AES-256`, `DES`, `RSA-2048`

### List Keys
```
GET /api/keys
Authorization: Bearer <token>

Response 200:
{
  "keys": [
    { "key_id": 1, "key_name": "My AES Key", "key_type": "symmetric",
      "algorithm": "AES-256", "created_at": "2025-01-15T10:00:00" }
  ]
}
```

### Get Key (no raw material exposed)
```
GET /api/keys/1
Authorization: Bearer <token>

Response 200:
{
  "key": { "key_id": 1, "key_name": "My AES Key", "algorithm": "AES-256",
           "key_type": "symmetric", "public_key": null }
}
```

---

## Encryption

### Encrypt Text
```
POST /api/encrypt/text
Authorization: Bearer <token>
Content-Type: application/json

{
  "plaintext": "Hello, World! This is secret.",
  "algorithm": "AES-256",
  "label": "Test encryption",
  "key_id": 1           // optional; omit to auto-generate
}

Response 200:
{
  "message": "Encrypted successfully.",
  "result": {
    "data_id":    1,
    "key_id":     1,
    "algorithm":  "AES-256",
    "ciphertext": "U2FsdGVkX1+...",
    "iv":         "abc123..."
  }
}
```

### Encrypt File (multipart)
```
POST /api/encrypt/file
Authorization: Bearer <token>
Content-Type: multipart/form-data

file=<binary>
algorithm=AES-256
label=My Document

Response 200:
{
  "message": "File encrypted successfully.",
  "result": { "data_id": 2, "key_id": 2, "algorithm": "AES-256", "file_name": "report.pdf" }
}
```

---

## Decryption

### Decrypt Text
```
POST /api/decrypt/text
Authorization: Bearer <token>
Content-Type: application/json

{ "data_id": 1 }

Response 200:
{
  "message": "Decrypted successfully.",
  "result": { "data_id": 1, "algorithm": "AES-256", "plaintext": "Hello, World! This is secret." }
}
```

### Decrypt File
```
POST /api/decrypt/file
Authorization: Bearer <token>
Content-Type: application/json

{ "data_id": 2 }

Response: Binary file download (Content-Disposition: attachment)
```

---

## Data / History

### List All Records
```
GET /api/data
Authorization: Bearer <token>

Response 200:
{
  "data": [
    {
      "data_id": 1, "label": "Test encryption", "data_type": "text",
      "algorithm": "AES-256", "key_name": "My AES Key",
      "ciphertext": "U2FsdGVkX1+...", "created_at": "2025-01-15T10:05:00"
    }
  ]
}
```

### Get Single Record
```
GET /api/data/1
Authorization: Bearer <token>

Response 200:
{
  "record": {
    "data_id": 1, "label": "Test encryption",
    "ciphertext": "U2FsdGVkX1+...", "iv": "abc123...",
    "algorithm_name": "AES-256", "created_at": "..."
  }
}
```

---

## Error Responses

All errors follow this format:
```json
{ "error": "Human-readable error message." }
```

HTTP Status codes:
- 400 – Bad Request (missing fields, invalid input)
- 401 – Unauthorized (bad credentials, expired token)
- 404 – Not Found
- 409 – Conflict (duplicate username/email)
- 500 – Internal Server Error

---

## cURL Examples

```bash
# 1. Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"secret123"}'

# 2. Login → capture token
TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"secret123"}' | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# 3. Encrypt text (auto-generates key)
curl -X POST http://localhost:5000/api/encrypt/text \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"plaintext":"My secret message","algorithm":"AES-256","label":"Test"}'

# 4. Decrypt (use data_id from step 3)
curl -X POST http://localhost:5000/api/decrypt/text \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"data_id":1}'

# 5. Encrypt a file
curl -X POST http://localhost:5000/api/encrypt/file \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/path/to/secret.pdf" \
  -F "algorithm=AES-256"

# 6. Decrypt and download
curl -X POST http://localhost:5000/api/decrypt/file \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"data_id":2}' \
  --output decrypted_secret.pdf
```
