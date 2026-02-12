-- Last.fm Music Recommendation App - Database Setup
-- Simple 3-table structure

CREATE DATABASE IF NOT EXISTS music_app;
USE music_app;

-- Table 1: Store tracks
CREATE TABLE IF NOT EXISTS tracks (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(300) NOT NULL,
    artist VARCHAR(300) NOT NULL,
    listeners INT DEFAULT 0,
    playcount INT DEFAULT 0,
    tags VARCHAR(500),
    url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_track (name, artist)
);

-- Table 2: Store which tracks users like
CREATE TABLE IF NOT EXISTS user_likes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    track_id INT NOT NULL,
    liked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (track_id) REFERENCES tracks(id),
    UNIQUE KEY unique_like (user_id, track_id)
);

-- Table 3: Store recommendations for users
CREATE TABLE IF NOT EXISTS recommendations (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    track_id INT NOT NULL,
    score FLOAT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (track_id) REFERENCES tracks(id)
);

-- Check if setup worked
SELECT 'Database setup complete!' AS status;
