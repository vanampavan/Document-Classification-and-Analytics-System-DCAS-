-- ============================================================
-- schema.sql — DCAS Database Schema
-- Run: mysql -u root -p < schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS dcas_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE dcas_db;

-- ── Users Table ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(80)  NOT NULL UNIQUE,
    email         VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(256) NOT NULL,
    role          ENUM('admin','user') NOT NULL DEFAULT 'user',
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login    DATETIME,
    INDEX idx_email (email),
    INDEX idx_role  (role)
);

-- ── Documents Table ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS documents (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    user_id             INT          NOT NULL,
    filename            VARCHAR(255) NOT NULL,          -- original filename
    stored_filename     VARCHAR(255) NOT NULL UNIQUE,   -- UUID-based stored name
    file_type           ENUM('pdf','docx','txt') NOT NULL,
    file_size_kb        FLOAT,
    file_hash           VARCHAR(64),                    -- SHA-256 for duplicate detection
    extracted_text      LONGTEXT,
    predicted_category  VARCHAR(80),
    confidence_score    FLOAT,                          -- 0.0 – 1.0
    algorithm_used      VARCHAR(50) DEFAULT 'LogisticRegression',
    summary             TEXT,                           -- AI-generated summary
    keywords            TEXT,                           -- comma-separated top keywords
    is_duplicate        BOOLEAN DEFAULT FALSE,
    upload_date         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user      (user_id),
    INDEX idx_category  (predicted_category),
    INDEX idx_date      (upload_date),
    INDEX idx_hash      (file_hash)
);

-- ── ML Model Metrics Table ───────────────────────────────────
CREATE TABLE IF NOT EXISTS model_metrics (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    algorithm   VARCHAR(50) NOT NULL,
    accuracy    FLOAT,
    precision_s FLOAT,
    recall_s    FLOAT,
    f1_score    FLOAT,
    trained_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── Activity Logs Table ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS activity_logs (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT,
    action      VARCHAR(100) NOT NULL,
    details     VARCHAR(255),
    ip_address  VARCHAR(45),
    log_time    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ── Seed: Default Admin User ─────────────────────────────────
-- Password: Admin@123  (bcrypt hash generated at runtime — update after first login)
INSERT IGNORE INTO users (username, email, password_hash, role)
VALUES (
    'admin',
    'admin@dcas.com',
    'PLACEHOLDER_REPLACE_WITH_BCRYPT',
    'admin'
);

-- ── Seed: Sample ML Metrics ──────────────────────────────────
INSERT IGNORE INTO model_metrics (algorithm, accuracy, precision_s, recall_s, f1_score)
VALUES
    ('NaiveBayes',          0.82, 0.81, 0.82, 0.81),
    ('RandomForest',        0.88, 0.87, 0.88, 0.87),
    ('LogisticRegression',  0.91, 0.90, 0.91, 0.90);
