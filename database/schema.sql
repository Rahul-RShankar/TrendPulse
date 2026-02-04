CREATE DATABASE IF NOT EXISTS trendpulse;
USE trendpulse;

CREATE TABLE IF NOT EXISTS segments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS keywords (
    id INT AUTO_INCREMENT PRIMARY KEY,
    text VARCHAR(255) NOT NULL,
    source_platform VARCHAR(50) NOT NULL,
    segment_id INT,
    estimated_search_volume INT,
    growth_rate FLOAT,
    competition_level VARCHAR(50),
    search_intent VARCHAR(50),
    opportunity_score FLOAT,
    status ENUM('discovered', 'scoring', 'scored', 'rejected', 'article_queued', 'completed') DEFAULT 'discovered',
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (segment_id) REFERENCES segments(id)
);

CREATE TABLE IF NOT EXISTS articles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    keyword_id INT,
    title VARCHAR(255),
    content LONGTEXT,
    meta_description TEXT,
    slug VARCHAR(255),
    header_hierarchy JSON,
    schema_markup JSON,
    status ENUM('draft', 'review', 'published', 'archived') DEFAULT 'draft',
    seo_score FLOAT,
    published_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (keyword_id) REFERENCES keywords(id)
);

-- Initial Segments
INSERT INTO segments (name, description) VALUES 
('Technology', 'Latest in tech, gadgets, and software'),
('Finance', 'Stock market, personal finance, and economy'),
('Crypto', 'Cryptocurrency, blockchain, and Web3'),
('Space', 'Space exploration, astronomy, and aerospace'),
('How-To', 'General guides and tutorials'),
('Engineering', 'Civil, mechanical, electrical engineering trends');
