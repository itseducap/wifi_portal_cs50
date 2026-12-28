-- ChatGPT suggested using a composite unique constraint
-- to prevent duplicate leads within the same business.

-- Full Setup Script --

-- SCRIPT --
CREATE DATABASE IF NOT EXISTS portal_wifi;

USE portal_wifi;

-- Create user_account table
CREATE TABLE IF NOT EXISTS user_account(
	id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(14) NOT NULL UNIQUE,
    tos_accepted_at DATETIME NOT NULL,
    is_active BOOL NOT NULL,
    session_version INT UNSIGNED DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    metadata JSON


);

-- Create leads table
CREATE TABLE IF NOT EXISTS leads(
	id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(14) NOT NULL,
    email VARCHAR(254) NOT NULL,
    
    user_id INT UNSIGNED NOT NULL,
    
    CONSTRAINT uq_lead_user_phone
    UNIQUE (user_id, phone),

    CONSTRAINT fk_lead_user
    FOREIGN KEY (user_id) REFERENCES user_account(id)
);

-- Create visit table
CREATE TABLE IF NOT EXISTS visit(
	id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    ssid VARCHAR(100) NOT NULL,
    mac VARCHAR(17) NOT NULL,
    tos_accepted_at DATETIME NOT NULL,
    created_at DATETIME NOT NULL,
    metadata JSON,
    
    lead_id INT UNSIGNED NOT NULL,
    
    constraint fk_visit_lead
    FOREIGN KEY (lead_id) REFERENCES leads(id)
);


-- SCRIPT END --



