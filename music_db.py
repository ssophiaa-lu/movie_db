from typing import List, Tuple, Set
import collections


# Schema creation
def create_schema_if_missing(mydb):
    """
    Create tables if they do not exist, matching the SQL schema.
    If the tables already exist, this has no effect.
    """
    cur = mydb.cursor()

    # Artists
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Artists (
            artist_id SMALLINT UNSIGNED AUTO_INCREMENT,
            artist_name VARCHAR(255) NOT NULL,
            PRIMARY KEY (artist_id),
            UNIQUE KEY uk_artist_name (artist_name),
            CHECK (CHAR_LENGTH(TRIM(artist_name)) > 0)
        );
    """)

    # Genres
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Genres (
            genre_id SMALLINT UNSIGNED AUTO_INCREMENT,
            genre_name VARCHAR(50) NOT NULL,
            PRIMARY KEY (genre_id),
            UNIQUE KEY uk_genre_name (genre_name),
            CHECK (CHAR_LENGTH(TRIM(genre_name)) > 0)
        );
    """)

    # Users
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Users (
            user_id SMALLINT UNSIGNED AUTO_INCREMENT,
            username VARCHAR(50) NOT NULL,
            PRIMARY KEY (user_id),
            UNIQUE KEY uk_username (username),
            CHECK (CHAR_LENGTH(TRIM(username)) > 0)
        );
    """)

    # Albums
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Albums (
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
    """)

    # Songs
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Songs (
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
    """)

    # Song_Genres
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Song_Genres (
            song_id SMALLINT UNSIGNED NOT NULL,
            genre_id SMALLINT UNSIGNED NOT NULL,
            PRIMARY KEY (song_id, genre_id),
            FOREIGN KEY (song_id) REFERENCES Songs(song_id) ON DELETE CASCADE,
            FOREIGN KEY (genre_id) REFERENCES Genres(genre_id) ON DELETE RESTRICT
        );
    """)

    # Ratings
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Ratings (
            user_id SMALLINT UNSIGNED NOT NULL,
            song_id SMALLINT UNSIGNED NOT NULL,
            rating TINYINT UNSIGNED NOT NULL CHECK (rating BETWEEN 1 AND 5),
            rating_date DATE NOT NULL,
            PRIMARY KEY (user_id, song_id),
            FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (song_id) REFERENCES Songs(song_id) ON DELETE CASCADE
        );
    """)

    mydb.commit()
    cur.close()


def clear_database(mydb):
    """
    Deletes all the rows from all the tables of the database.
    If a table has a foreign key to a parent table, it is deleted before 
    deleting the parent table, otherwise the database system will throw an error. 

    Args:
        mydb: database connection
    """
    create_schema_if_missing(mydb)
    cur = mydb.cursor()

    # Delete from children first due to FK constraints
    cur.execute("DELETE FROM Ratings")
    cur.execute("DELETE FROM Song_Genres")
    cur.execute("DELETE FROM Songs")
    cur.execute("DELETE FROM Albums")
    cur.execute("DELETE FROM Users")
    cur.execute("DELETE FROM Genres")
    cur.execute("DELETE FROM Artists")

    # Reset AUTO_INCREMENT counters (optional but nice for tests)
    try:
        cur.execute("ALTER TABLE Ratings AUTO_INCREMENT = 1")
        cur.execute("ALTER TABLE Song_Genres AUTO_INCREMENT = 1")
        cur.execute("ALTER TABLE Songs AUTO_INCREMENT = 1")
        cur.execute("ALTER TABLE Albums AUTO_INCREMENT = 1")
        cur.execute("ALTER TABLE Users AUTO_INCREMENT = 1")
        cur.execute("ALTER TABLE Genres AUTO_INCREMENT = 1")
        cur.execute("ALTER TABLE Artists AUTO_INCREMENT = 1")
    except Exception:
        pass

    mydb.commit()
    cur.close()


def _validate_and_clean_string(value, field_name: str) -> str:
    """
    Validate and clean a string value.
    - Must not be None
    - Must not be empty after trimming
    - Returns trimmed string
    Raises ValueError if invalid.
    """
    if value is None:
        raise ValueError(f"{field_name} cannot be None")
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty/whitespace only")
    return cleaned


def _validate_date(date_str: str) -> bool:
    """
    Validate date string to be in YYYY-MM-DD format and represent a valid date.
    We will rely on MySQL to reject invalid dates, but we also guard against
    obviously invalid formats.
    """
    if not isinstance(date_str, str):
        return False

    # Very simple check: must be 10 chars and contain two '-' at positions 4 and 7.
    if len(date_str) != 10 or date_str[4] != "-" or date_str[7] != "-":
        return False

    y, m, d = date_str.split("-")
    if not (y.isdigit() and m.isdigit() and d.isdigit()):
        return False
    if not (1 <= int(m) <= 12):
        return False
    if not (1 <= int(d) <= 31):
        return False

    return True


def _get_or_create_artist(cur, artist_name: str) -> int:
    """Get existing artist_id or create new artist and return its id."""
    cleaned_name = _validate_and_clean_string(artist_name, "Artist name")

    # Try to find existing artist (case-insensitive by MySQL collation)
    cur.execute("SELECT artist_id FROM Artists WHERE artist_name = %s", (cleaned_name,))
    row = cur.fetchone()
    if row:
        return row[0]
    # Insert new artist
    cur.execute("INSERT INTO Artists (artist_name) VALUES (%s)", (cleaned_name,))
    return cur.lastrowid


def _get_or_create_genre(cur, genre_name: str) -> int:
    """Get existing genre_id or create new genre and return its id."""
    cleaned_name = _validate_and_clean_string(genre_name, "Genre name")

    # Try to find existing genre (case-insensitive by MySQL collation)
    cur.execute("SELECT genre_id FROM Genres WHERE genre_name = %s", (cleaned_name,))
    row = cur.fetchone()
    if row:
        return row[0]
    # Insert new genre
    cur.execute("INSERT INTO Genres (genre_name) VALUES (%s)", (cleaned_name,))
    return cur.lastrowid


def _normalize_genres(gen_iter) -> List[str]:
    """
    Helper: take genres field that might be a tuple/list or a single string
    and return a cleaned list of non-empty genre names.
    Handles None, empty strings, whitespace-only strings.
    """
    if gen_iter is None:
        return []

    if isinstance(gen_iter, str):
        gen_list = [gen_iter]
    else:
        try:
            gen_list = list(gen_iter)
        except TypeError:
            # Not iterable and not string => invalid
            return []

    cleaned = []
    for g in gen_list:
        if g is None:
            continue
        if not isinstance(g, str):
            continue
        trimmed = g.strip()
        if trimmed:
            cleaned.append(trimmed)
    return cleaned


def load_single_songs(mydb, single_songs: List[Tuple[str, Tuple[str, ...], str, str]]) -> Set[Tuple[str, str]]:
    """
    Add single songs to the database. 

    Args:
        mydb: database connection
        
        single_songs: List of single songs to add. Each single song is a tuple of the form:
              (song title, genre names, artist name, release date)
        Genre names is a tuple since a song could belong to multiple genres
        Release date is of the form yyyy-dd-mm

    Returns:
        Set[Tuple[str,str]]: set of (song,artist) for combinations that already exist 
        in the database and were not added (rejected). 
        Set is empty if there are no rejects.
    """
    create_schema_if_missing(mydb)
    cur = mydb.cursor()
    rejected: Set[Tuple[str, str]] = set()

    for entry in single_songs:
        if len(entry) != 4:
            # Malformed tuple - reject silently (we don't know mapping)
            continue

        song_title, genres_iter, artist_name, release_date = entry

        # Validate song title and artist name
        try:
            cleaned_artist = _validate_and_clean_string(artist_name, "Artist name")
            cleaned_title = _validate_and_clean_string(song_title, "Song title")
        except ValueError:
            rejected.add((song_title, artist_name))
            continue

        # Validate date format
        if not _validate_date(release_date):
            rejected.add((song_title, artist_name))
            continue

        # Normalize genres
        genres_list = _normalize_genres(genres_iter)
        if not genres_list:
            # Every song must have at least one genre
            rejected.add((song_title, artist_name))
            continue

        # Ensure artist exists
        try:
            artist_id = _get_or_create_artist(cur, cleaned_artist)
        except ValueError:
            rejected.add((song_title, artist_name))
            continue

        # Check for duplicate song for this artist (case-insensitive by MySQL collation)
        cur.execute(
            "SELECT song_id FROM Songs WHERE artist_id = %s AND song_title = %s",
            (artist_id, cleaned_title),
        )
        if cur.fetchone():
            # Duplicate - REJECT
            rejected.add((song_title, artist_name))
            continue

        # Insert song as single (album_id = NULL)
        try:
            cur.execute(
                "INSERT INTO Songs (song_title, artist_id, album_id, release_date) "
                "VALUES (%s, %s, %s, %s)",
                (cleaned_title, artist_id, None, release_date),
            )
            song_id = cur.lastrowid

            # Attach all genres
            for g in genres_list:
                genre_id = _get_or_create_genre(cur, g)
                cur.execute(
                    "INSERT INTO Song_Genres (song_id, genre_id) VALUES (%s, %s)",
                    (song_id, genre_id),
                )
        except Exception:
            # If any insertion fails, mark as rejected
            rejected.add((song_title, artist_name))
            continue

    mydb.commit()
    cur.close()
    return rejected


def get_most_prolific_individual_artists(mydb, n: int, year_range: Tuple[int, int]) -> List[Tuple[str, int]]:
    """
    Get the top n most prolific individual artists by number of singles released
    (songs with album_id IS NULL) in a year range. 
    Break ties by alphabetical order of artist name.

    Args:
        mydb: database connection
        n: how many to get
        year_range: tuple, e.g. (2015,2020)

    Returns:
        List[Tuple[str,int]]: list of (artist name, number of songs) tuples.
    """
    create_schema_if_missing(mydb)
    start_year, end_year = year_range
    cur = mydb.cursor()

    cur.execute("""
        SELECT a.artist_name, COUNT(*) AS cnt
        FROM Songs s
        JOIN Artists a ON s.artist_id = a.artist_id
        WHERE s.album_id IS NULL
          AND YEAR(s.release_date) BETWEEN %s AND %s
        GROUP BY a.artist_id, a.artist_name
        ORDER BY cnt DESC, a.artist_name ASC
        LIMIT %s
    """, (start_year, end_year, n))

    rows = cur.fetchall()
    cur.close()

    return [(row[0], int(row[1])) for row in rows]


def get_artists_last_single_in_year(mydb, year: int) -> Set[str]:
    """
    Get all artists who released their last single in the given year.
    "Last single" means: among all singles (album_id IS NULL) for that artist,
    the one with the maximum release year is the given year.
    
    Args:
        mydb: database connection
        year: year of last release
        
    Returns:
        Set[str]: set of artist names
    """
    create_schema_if_missing(mydb)
    cur = mydb.cursor()

    cur.execute("""
        SELECT a.artist_name
        FROM Artists a
        JOIN (
            SELECT artist_id, MAX(YEAR(release_date)) AS last_single_year
            FROM Songs
            WHERE album_id IS NULL
            GROUP BY artist_id
        ) AS t
        ON a.artist_id = t.artist_id
        WHERE t.last_single_year = %s
    """, (year,))

    rows = cur.fetchall()
    cur.close()

    return {row[0] for row in rows}


def load_albums(mydb, albums: List[Tuple[str, str, str, str, List[str]]]) -> Set[Tuple[str, str]]:
    """
    Add albums to the database. 
    
    REJECTION RULES:
    1. Reject if album already exists for this artist
    2. Reject if album contains duplicate song titles within itself
    3. Reject if ANY song in the album conflicts with existing songs by this artist
    
    Args:
        mydb: database connection
        
        albums: List of albums to add. Each album is a tuple of the form:
              (album title, genre, artist name, release date, list of song titles) 
        Release date is of the form yyyy-dd-mm

    Returns:
        Set[Tuple[str,str]]: set of (album, artist) combinations that were not added (rejected) 
        because the artist already has an album of the same title.
        Set is empty if there are no rejects.
    """
    create_schema_if_missing(mydb)
    cur = mydb.cursor()
    rejected: Set[Tuple[str, str]] = set()

    for alb in albums:
        if len(alb) != 5:
            # malformed album tuple
            continue

        album_title, album_genre_raw, artist_name, album_release_date, song_titles = alb

        # Validate album and artist strings first
        try:
            cleaned_artist = _validate_and_clean_string(artist_name, "Artist name")
            cleaned_album = _validate_and_clean_string(album_title, "Album title")
        except ValueError:
            rejected.add((album_title, artist_name))
            continue

        # Validate date
        if not _validate_date(album_release_date):
            rejected.add((album_title, artist_name))
            continue

        # Normalize album genre (we expect exactly one after cleaning; take first)
        genres_list = _normalize_genres(album_genre_raw)
        if not genres_list:
            # No valid genre => reject album
            rejected.add((album_title, artist_name))
            continue
        # Take lexicographically smallest trimmed genre name
        chosen_genre_name = sorted(genres_list)[0]

        # Ensure artist exists
        try:
            artist_id = _get_or_create_artist(cur, cleaned_artist)
        except ValueError:
            rejected.add((album_title, artist_name))
            continue

        # Check if this album already exists for this artist (case-insensitive)
        cur.execute(
            "SELECT album_id FROM Albums WHERE artist_id = %s AND album_name = %s",
            (artist_id, cleaned_album),
        )
        if cur.fetchone():
            # Album already exists - REJECT
            rejected.add((album_title, artist_name))
            continue

        # Process and validate all song titles in the album
        if not isinstance(song_titles, (list, tuple)):
            song_titles = []

        cleaned_song_titles = []
        for s_title in song_titles:
            try:
                cleaned_song_title = _validate_and_clean_string(s_title, "Song title")
                cleaned_song_titles.append(cleaned_song_title)
            except ValueError:
                # Skip invalid song titles
                continue

        # RULE 1: Check for duplicate song titles WITHIN the album
        if len(cleaned_song_titles) != len(set(cleaned_song_titles)):
            # Album has internal duplicates - REJECT entire album
            rejected.add((album_title, artist_name))
            continue

        # RULE 2: Check if ANY song conflicts with existing songs by this artist
        has_conflict = False
        for cleaned_song_title in cleaned_song_titles:
            cur.execute(
                "SELECT song_id FROM Songs WHERE artist_id = %s AND song_title = %s",
                (artist_id, cleaned_song_title),
            )
            if cur.fetchone():
                # Found a duplicate - reject entire album
                has_conflict = True
                break

        if has_conflict:
            rejected.add((album_title, artist_name))
            continue

        # All validations passed - proceed with insertion
        # Ensure album genre exists
        try:
            album_genre_id = _get_or_create_genre(cur, chosen_genre_name)
        except ValueError:
            rejected.add((album_title, artist_name))
            continue

        # Insert the album
        try:
            cur.execute(
                "INSERT INTO Albums (album_name, artist_id, genre_id, release_date) "
                "VALUES (%s, %s, %s, %s)",
                (cleaned_album, artist_id, album_genre_id, album_release_date),
            )
            album_id = cur.lastrowid
        except Exception:
            rejected.add((album_title, artist_name))
            continue

        # Insert all songs for this album
        for cleaned_song_title in cleaned_song_titles:
            try:
                cur.execute(
                    "INSERT INTO Songs (song_title, artist_id, album_id, release_date) "
                    "VALUES (%s, %s, %s, %s)",
                    (cleaned_song_title, artist_id, album_id, album_release_date),
                )
                song_id = cur.lastrowid

                # Insert into Song_Genres with album's genre
                cur.execute(
                    "INSERT INTO Song_Genres (song_id, genre_id) VALUES (%s, %s)",
                    (song_id, album_genre_id),
                )
            except Exception:
                # If we fail to insert a particular song, continue with next
                # (Though this shouldn't happen since we validated already)
                continue

    mydb.commit()
    cur.close()
    return rejected


def get_top_song_genres(mydb, n: int) -> List[Tuple[str, int]]:
    """
    Get n genres that are most represented in terms of number of songs in that genre.
    Songs include singles as well as songs in albums. 
    
    Args:
        mydb: database connection
        n: number of genres

    Returns:
        List[Tuple[str,int]]: list of tuples (genre,number_of_songs), from most represented to
        least represented genre. If number of genres is less than n, returns all.
        Ties broken by alphabetical order of genre names.
    """
    create_schema_if_missing(mydb)
    cur = mydb.cursor()

    cur.execute("""
        SELECT g.genre_name, COUNT(sg.song_id) AS cnt
        FROM Genres g
        JOIN Song_Genres sg ON g.genre_id = sg.genre_id
        GROUP BY g.genre_id, g.genre_name
        ORDER BY cnt DESC, g.genre_name ASC
        LIMIT %s
    """, (n,))

    rows = cur.fetchall()
    cur.close()

    return [(row[0], int(row[1])) for row in rows]


def get_album_and_single_artists(mydb) -> Set[str]:
    """
    Get artists who have released albums as well as singles.

    Args:
        mydb; database connection

    Returns:
        Set[str]: set of artist names
    """
    create_schema_if_missing(mydb)
    cur = mydb.cursor()

    cur.execute("""
        SELECT DISTINCT a.artist_name
        FROM Artists a
        WHERE EXISTS (
            SELECT 1 FROM Albums al
            WHERE al.artist_id = a.artist_id
        )
        AND EXISTS (
            SELECT 1 FROM Songs s
            WHERE s.artist_id = a.artist_id
              AND s.album_id IS NULL
        )
    """)

    rows = cur.fetchall()
    cur.close()

    return {row[0] for row in rows}


def load_users(mydb, users: List[str]) -> Set[str]:
    """
    Add users to the database. 

    Args:
        mydb: database connection
        users: list of usernames

    Returns:
        Set[str]: set of all usernames that were not added (rejected) because 
        they are duplicates of existing users.
        Set is empty if there are no rejects.
    """
    create_schema_if_missing(mydb)
    cur = mydb.cursor()
    rejected: Set[str] = set()

    for u in users:
        if u is None:
            rejected.add("")
            continue

        if not isinstance(u, str):
            rejected.add(str(u))
            continue

        cleaned = u.strip()
        if not cleaned:
            # Empty or whitespace-only => reject
            rejected.add(u)
            continue

        # Check if this username already exists (case-insensitive by MySQL collation)
        cur.execute("SELECT user_id FROM Users WHERE username = %s", (cleaned,))
        if cur.fetchone():
            # Duplicate
            rejected.add(u)
            continue

        try:
            cur.execute("INSERT INTO Users (username) VALUES (%s)", (cleaned,))
        except Exception:
            rejected.add(u)
            continue

    mydb.commit()
    cur.close()
    return rejected


def load_song_ratings(mydb, song_ratings: List[Tuple[str, Tuple[str, str], int, str]]) -> Set[Tuple[str, str, str]]:
    """
    Load ratings for songs, which are either singles or songs in albums. 

    Args:
        mydb: database connection
        song_ratings: list of rating tuples of the form:
            (rater, (artist, song), rating, date)
        
        The rater is a username, the (artist,song) tuple refers to the uniquely identifiable song to be rated.

    Returns:
        Set[Tuple[str,str,str]]: set of (username,artist,song) tuples that are rejected, for any of the following
        reasons:
        (a) username (rater) is not in the database, or
        (b) username is in database but (artist,song) combination is not in the database, or
        (c) username has already rated (artist,song) combination, or
        (d) everything else is legit, but rating is not in range 1..5
        
        An empty set is returned if there are no rejects.  
    """
    create_schema_if_missing(mydb)
    cur = mydb.cursor()
    rejected: Set[Tuple[str, str, str]] = set()

    for rating_entry in song_ratings:
        if len(rating_entry) != 4:
            # malformed rating
            continue

        username, song_tuple, rating_val, rating_date = rating_entry
        
        # Extract artist and song from tuple
        if not isinstance(song_tuple, (tuple, list)) or len(song_tuple) != 2:
            # If not proper tuple format, try to handle gracefully
            if hasattr(rating_entry, '__iter__') and len(rating_entry) >= 4:
                # Might be flattened
                artist_name = rating_entry[1]
                song_title = rating_entry[2] if len(rating_entry) > 2 else ""
            else:
                continue
        else:
            artist_name, song_title = song_tuple

        # Check that user exists
        if username is None or not isinstance(username, str):
            rejected.add((str(username), str(artist_name), str(song_title)))
            continue

        uname_cleaned = username.strip()
        if not uname_cleaned:
            rejected.add((username, str(artist_name), str(song_title)))
            continue

        cur.execute("SELECT user_id FROM Users WHERE username = %s", (uname_cleaned,))
        row = cur.fetchone()
        if not row:
            rejected.add((username, artist_name, song_title))
            continue
        user_id = row[0]

        # Check that (artist, song) exists
        try:
            cleaned_artist = _validate_and_clean_string(artist_name, "Artist name")
            cleaned_title = _validate_and_clean_string(song_title, "Song title")
        except ValueError:
            rejected.add((username, artist_name, song_title))
            continue

        cur.execute("""
            SELECT s.song_id
            FROM Songs s
            JOIN Artists a ON s.artist_id = a.artist_id
            WHERE a.artist_name = %s AND s.song_title = %s
        """, (cleaned_artist, cleaned_title))
        r = cur.fetchone()
        if not r:
            rejected.add((username, artist_name, song_title))
            continue
        song_id = r[0]

        # Check rating bounds and integer type
        if not isinstance(rating_val, int):
            rejected.add((username, artist_name, song_title))
            continue
        if rating_val < 1 or rating_val > 5:
            rejected.add((username, artist_name, song_title))
            continue

        # Validate date
        if not _validate_date(rating_date):
            rejected.add((username, artist_name, song_title))
            continue

        # Check if user has already rated this song
        cur.execute(
            "SELECT 1 FROM Ratings WHERE user_id = %s AND song_id = %s",
            (user_id, song_id),
        )
        if cur.fetchone():
            rejected.add((username, artist_name, song_title))
            continue

        # Insert rating
        try:
            cur.execute(
                "INSERT INTO Ratings (user_id, song_id, rating, rating_date) "
                "VALUES (%s, %s, %s, %s)",
                (user_id, song_id, rating_val, rating_date),
            )
        except Exception:
            rejected.add((username, artist_name, song_title))
            continue

    mydb.commit()
    cur.close()
    return rejected


def get_most_rated_songs(mydb, year_range: Tuple[int, int], n: int) -> List[Tuple[str, str, int]]:
    """
    Get the top n most rated songs in the given year range (both inclusive), 
    ranked from most rated to least rated. 
    "Most rated" refers to number of ratings, not actual rating scores. 
    Ties are broken in alphabetical order of song title.
    """
    create_schema_if_missing(mydb)
    start_year, end_year = year_range
    cur = mydb.cursor()

    # Order by song_title for tie-breaking (as per docstring)
    cur.execute("""
        SELECT s.song_title, ar.artist_name, COUNT(*) AS cnt
        FROM Ratings r
        JOIN Songs s ON r.song_id = s.song_id
        JOIN Artists ar ON s.artist_id = ar.artist_id
        WHERE YEAR(r.rating_date) BETWEEN %s AND %s
        GROUP BY s.song_id, s.song_title, ar.artist_name
        ORDER BY cnt DESC, s.song_title ASC
        LIMIT %s
    """, (start_year, end_year, n))

    rows = cur.fetchall()
    cur.close()

    # Return (song_title, artist_name, count)
    return [(row[0], row[1], int(row[2])) for row in rows]


def get_most_engaged_users(mydb, year_range: Tuple[int, int], n: int) -> List[Tuple[str, int]]:
    """
    Get the top n most engaged users, in terms of number of songs they have rated.
    Break ties by alphabetical order of usernames.
    """
    create_schema_if_missing(mydb)
    start_year, end_year = year_range
    cur = mydb.cursor()

    cur.execute("""
        SELECT u.username, COUNT(*) AS cnt
        FROM Ratings r
        JOIN Users u ON r.user_id = u.user_id
        WHERE YEAR(r.rating_date) BETWEEN %s AND %s
        GROUP BY u.user_id, u.username
        ORDER BY cnt DESC, u.username ASC
        LIMIT %s
    """, (start_year, end_year, n))

    rows = cur.fetchall()
    cur.close()

    return [(row[0], int(row[1])) for row in rows]


if __name__ == "__main__":
    pass

