-- music_db schema (cleaned for Autolab)

-- Turn off checks while creating schema
/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
 /*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
 /*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
 /*!40101 SET NAMES utf8mb4 */;
 /*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
 /*!40103 SET TIME_ZONE='+00:00' */;
 /*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
 /*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
 /*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;

-- -------------------------------------------------------------------
-- Table: Artists
-- -------------------------------------------------------------------
DROP TABLE IF EXISTS `Artists`;
CREATE TABLE `Artists` (
  `artist_id` SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `artist_name` VARCHAR(255) NOT NULL,
  PRIMARY KEY (`artist_id`),
  UNIQUE KEY `uk_artist_name` (`artist_name`),
  CONSTRAINT `artists_chk_1` CHECK (CHAR_LENGTH(TRIM(`artist_name`)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -------------------------------------------------------------------
-- Table: Genres
-- -------------------------------------------------------------------
DROP TABLE IF EXISTS `Genres`;
CREATE TABLE `Genres` (
  `genre_id` SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `genre_name` VARCHAR(50) NOT NULL,
  PRIMARY KEY (`genre_id`),
  UNIQUE KEY `uk_genre_name` (`genre_name`),
  CONSTRAINT `genres_chk_1` CHECK (CHAR_LENGTH(TRIM(`genre_name`)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -------------------------------------------------------------------
-- Table: Users
-- -------------------------------------------------------------------
DROP TABLE IF EXISTS `Users`;
CREATE TABLE `Users` (
  `user_id` SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `username` VARCHAR(50) NOT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `uk_username` (`username`),
  CONSTRAINT `users_chk_1` CHECK (CHAR_LENGTH(TRIM(`username`)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -------------------------------------------------------------------
-- Table: Albums
-- -------------------------------------------------------------------
DROP TABLE IF EXISTS `Albums`;
CREATE TABLE `Albums` (
  `album_id` SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `album_name` VARCHAR(255) NOT NULL,
  `artist_id` SMALLINT UNSIGNED NOT NULL,
  `genre_id` SMALLINT UNSIGNED NOT NULL,
  `release_date` DATE NOT NULL,
  PRIMARY KEY (`album_id`),
  UNIQUE KEY `uk_album_artist` (`album_name`,`artist_id`),
  KEY `artist_id` (`artist_id`),
  KEY `genre_id` (`genre_id`),
  CONSTRAINT `albums_ibfk_1` FOREIGN KEY (`artist_id`) REFERENCES `Artists` (`artist_id`) ON DELETE RESTRICT,
  CONSTRAINT `albums_ibfk_2` FOREIGN KEY (`genre_id`) REFERENCES `Genres` (`genre_id`) ON DELETE RESTRICT,
  CONSTRAINT `albums_chk_1` CHECK (CHAR_LENGTH(TRIM(`album_name`)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -------------------------------------------------------------------
-- Table: Songs
-- -------------------------------------------------------------------
DROP TABLE IF EXISTS `Songs`;
CREATE TABLE `Songs` (
  `song_id` SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `song_title` VARCHAR(255) NOT NULL,
  `artist_id` SMALLINT UNSIGNED NOT NULL,
  `album_id` SMALLINT UNSIGNED DEFAULT NULL,
  `release_date` DATE NOT NULL,
  PRIMARY KEY (`song_id`),
  UNIQUE KEY `uk_song_artist` (`song_title`,`artist_id`),
  KEY `artist_id` (`artist_id`),
  KEY `album_id` (`album_id`),
  CONSTRAINT `songs_ibfk_1` FOREIGN KEY (`artist_id`) REFERENCES `Artists` (`artist_id`) ON DELETE RESTRICT,
  CONSTRAINT `songs_ibfk_2` FOREIGN KEY (`album_id`) REFERENCES `Albums` (`album_id`) ON DELETE RESTRICT,
  CONSTRAINT `songs_chk_1` CHECK (CHAR_LENGTH(TRIM(`song_title`)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -------------------------------------------------------------------
-- Table: Song_Genres
-- -------------------------------------------------------------------
DROP TABLE IF EXISTS `Song_Genres`;
CREATE TABLE `Song_Genres` (
  `song_id` SMALLINT UNSIGNED NOT NULL,
  `genre_id` SMALLINT UNSIGNED NOT NULL,
  PRIMARY KEY (`song_id`,`genre_id`),
  KEY `genre_id` (`genre_id`),
  CONSTRAINT `song_genres_ibfk_1` FOREIGN KEY (`song_id`) REFERENCES `Songs` (`song_id`) ON DELETE CASCADE,
  CONSTRAINT `song_genres_ibfk_2` FOREIGN KEY (`genre_id`) REFERENCES `Genres` (`genre_id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- -------------------------------------------------------------------
-- Table: Ratings
-- -------------------------------------------------------------------
DROP TABLE IF EXISTS `Ratings`;
CREATE TABLE `Ratings` (
  `user_id` SMALLINT UNSIGNED NOT NULL,
  `song_id` SMALLINT UNSIGNED NOT NULL,
  `rating` TINYINT UNSIGNED NOT NULL,
  `rating_date` DATE NOT NULL,
  PRIMARY KEY (`user_id`,`song_id`),
  KEY `song_id` (`song_id`),
  CONSTRAINT `ratings_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `Users` (`user_id`) ON DELETE CASCADE,
  CONSTRAINT `ratings_ibfk_2` FOREIGN KEY (`song_id`) REFERENCES `Songs` (`song_id`) ON DELETE CASCADE,
  CONSTRAINT `ratings_chk_1` CHECK (`rating` BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- No data is preloaded; Autolab / your Python code will insert everything.

-- Restore session settings
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;
 /*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
 /*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
 /*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
 /*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
 /*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
 /*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
