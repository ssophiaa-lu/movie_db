USE shl97_music_db;

-- ============================================
-- 1. Artists Table
-- ============================================
CREATE TABLE Artists (
   artist_id SMALLINT UNSIGNED AUTO_INCREMENT,
   artist_name VARCHAR(255) NOT NULL,
   PRIMARY KEY (artist_id),
   UNIQUE KEY uk_artist_name (artist_name),
   CHECK (CHAR_LENGTH(TRIM(artist_name)) > 0)
);

-- ============================================
-- 2. Genres Table
-- ============================================
CREATE TABLE Genres (
   genre_id SMALLINT UNSIGNED AUTO_INCREMENT,
   genre_name VARCHAR(50) NOT NULL,
   PRIMARY KEY (genre_id),
   UNIQUE KEY uk_genre_name (genre_name),
   CHECK (CHAR_LENGTH(TRIM(genre_name)) > 0)
);

-- ============================================
-- 3. Users Table
-- ============================================
CREATE TABLE Users (
   user_id SMALLINT UNSIGNED AUTO_INCREMENT,
   username VARCHAR(50) NOT NULL,
   PRIMARY KEY (user_id),
   UNIQUE KEY uk_username (username),
   CHECK (CHAR_LENGTH(TRIM(username)) > 0)
);

-- ============================================
-- 4. Albums Table
-- ============================================
CREATE TABLE Albums (
   album_id SMALLINT UNSIGNED AUTO_INCREMENT,
   album_name VARCHAR(255) NOT NULL,
   artist_id SMALLINT UNSIGNED NOT NULL,
   genre_id SMALLINT UNSIGNED NOT NULL,
   release_date DATE NOT NULL,
   PRIMARY KEY (album_id),
   UNIQUE KEY uk_album_artist (album_name, artist_id),
   FOREIGN KEY (artist_id) REFERENCES Artists(artist_id) ON DELETE RESTRICT,
   FOREIGN KEY (genre_id) REFERENCES Genres(genre_id) ON DELETE RESTRICT,
   CHECK (CHAR_LENGTH(TRIM(album_name)) > 0)
);

-- ============================================
-- 5. Songs Table
-- ============================================
CREATE TABLE Songs (
   song_id SMALLINT UNSIGNED AUTO_INCREMENT,
   song_title VARCHAR(255) NOT NULL,
   artist_id SMALLINT UNSIGNED NOT NULL,
   album_id SMALLINT UNSIGNED NULL,
   release_date DATE NOT NULL,
   PRIMARY KEY (song_id),
   UNIQUE KEY uk_song_artist (song_title, artist_id),
   FOREIGN KEY (artist_id) REFERENCES Artists(artist_id) ON DELETE RESTRICT,
   FOREIGN KEY (album_id) REFERENCES Albums(album_id) ON DELETE RESTRICT,
   CHECK (CHAR_LENGTH(TRIM(song_title)) > 0)
);

-- ============================================
-- 6. Song_Genres Table (junction)
-- ============================================
CREATE TABLE Song_Genres (
   song_id SMALLINT UNSIGNED NOT NULL,
   genre_id SMALLINT UNSIGNED NOT NULL,
   PRIMARY KEY (song_id, genre_id),
   FOREIGN KEY (song_id) REFERENCES Songs(song_id) ON DELETE CASCADE,
   FOREIGN KEY (genre_id) REFERENCES Genres(genre_id) ON DELETE RESTRICT
);

-- ============================================
-- 7. Ratings Table
-- ============================================
CREATE TABLE Ratings (
   user_id SMALLINT UNSIGNED NOT NULL,
   song_id SMALLINT UNSIGNED NOT NULL,
   rating TINYINT UNSIGNED NOT NULL CHECK (rating BETWEEN 1 AND 5),
   rating_date DATE NOT NULL,
   PRIMARY KEY (user_id, song_id),
   FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
   FOREIGN KEY (song_id) REFERENCES Songs(song_id) ON DELETE CASCADE
);
