-- ============================================================
-- Encryption & Decryption Tool - MySQL Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS crypto_tool CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE crypto_tool;

-- -----------------------------------------------
-- USER TABLE
-- -----------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(80)  NOT NULL UNIQUE,
    email       VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------
-- ALGORITHM TABLE
-- -----------------------------------------------
CREATE TABLE IF NOT EXISTS algorithms (
    algorithm_id  INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(50)  NOT NULL UNIQUE,
    type          ENUM('symmetric','asymmetric','hashing') NOT NULL,
    description   TEXT
);

INSERT INTO algorithms (name, type, description) VALUES
  ('AES-128', 'symmetric',   'AES with 128-bit key (CBC mode)'),
  ('AES-192', 'symmetric',   'AES with 192-bit key (CBC mode)'),
  ('AES-256', 'symmetric',   'AES with 256-bit key (CBC mode)'),
  ('DES',     'symmetric',   'DES 64-bit key (legacy, not recommended)'),
  ('RSA-2048','asymmetric',  'RSA 2048-bit key pair'),
  ('SHA-256', 'hashing',     'SHA-256 one-way hash');

-- -----------------------------------------------
-- KEYS TABLE
-- -----------------------------------------------
CREATE TABLE IF NOT EXISTS `keys` (
    key_id      INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    key_name    VARCHAR(100),
    key_value   TEXT NOT NULL,          -- base64-encoded; RSA private key PEM (encrypted)
    public_key  TEXT,                   -- RSA public key PEM (asymmetric only)
    key_type    ENUM('symmetric','asymmetric') NOT NULL,
    algorithm   VARCHAR(50),
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- -----------------------------------------------
-- DATA TABLE
-- -----------------------------------------------
CREATE TABLE IF NOT EXISTS data (
    data_id      INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    key_id       INT,
    algorithm_id INT,
    label        VARCHAR(200),
    plaintext    TEXT,                  -- NULL after encryption (optional storage)
    ciphertext   LONGTEXT,
    iv           VARCHAR(255),          -- base64-encoded IV for AES
    data_type    ENUM('text','file') DEFAULT 'text',
    file_name    VARCHAR(255),
    created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)      REFERENCES users(user_id)      ON DELETE CASCADE,
    FOREIGN KEY (key_id)       REFERENCES `keys`(key_id)      ON DELETE SET NULL,
    FOREIGN KEY (algorithm_id) REFERENCES algorithms(algorithm_id) ON DELETE SET NULL
);

-- -----------------------------------------------
-- SESSION / TOKENS (for JWT blacklist)
-- -----------------------------------------------
CREATE TABLE IF NOT EXISTS revoked_tokens (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    jti        VARCHAR(255) NOT NULL UNIQUE,
    revoked_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
