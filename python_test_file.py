"""
Comprehensive test suite for load_albums function.

This test suite validates that the load_albums function correctly:
1. Rejects albums with duplicate song titles within the album itself
2. Rejects albums if any song conflicts with existing songs by that artist
3. Accepts valid albums and inserts them correctly

To run these tests, you need a MySQL database connection.
"""

import mysql.connector
from typing import Set, Tuple


def setup_test_db():
    """
    Setup test database connection.
    Modify these parameters for your environment.
    """
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="sprinkles",
        database="shl97_music_db"
    )


def test_album_with_internal_duplicates():
    """
    Test Case 1: Album contains duplicate song titles within itself
    Expected: Album should be REJECTED
    """
    print("\n=== Test 1: Album with Internal Duplicates ===")
    
    from music_db import clear_database, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    # Album with duplicate songs "Song A" appearing twice
    albums = [
        ('Album 1', 'Rock', 'Artist A', '2020-01-01', ['Song A', 'Song B', 'Song A'])
    ]
    
    rejected = load_albums(mydb, albums)
    
    # Should be rejected
    assert ('Album 1', 'Artist A') in rejected, "Album with internal duplicates should be rejected"
    
    # Verify album was not inserted
    cur = mydb.cursor()
    cur.execute("SELECT COUNT(*) FROM Albums")
    count = cur.fetchone()[0]
    assert count == 0, "No albums should be inserted"
    cur.close()
    
    print("✓ Album with internal duplicates correctly REJECTED")
    mydb.close()


def test_album_conflicts_with_existing_single():
    """
    Test Case 2: Album contains a song that conflicts with an existing single
    Expected: Album should be REJECTED
    """
    print("\n=== Test 2: Album Conflicts with Existing Single ===")
    
    from music_db import clear_database, load_single_songs, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    # First, add a single
    singles = [
        ('Single Song', ('Pop',), 'Artist B', '2019-06-15')
    ]
    load_single_songs(mydb, singles)
    
    # Now try to add an album by same artist with a song that has the same name
    albums = [
        ('Album 2', 'Rock', 'Artist B', '2020-03-10', ['New Song', 'Single Song', 'Another Song'])
    ]
    
    rejected = load_albums(mydb, albums)
    
    # Should be rejected because 'Single Song' already exists as a single
    assert ('Album 2', 'Artist B') in rejected, "Album conflicting with single should be rejected"
    
    # Verify album was not inserted
    cur = mydb.cursor()
    cur.execute("SELECT COUNT(*) FROM Albums")
    count = cur.fetchone()[0]
    assert count == 0, "No albums should be inserted"
    
    # Verify the single still exists
    cur.execute("SELECT COUNT(*) FROM Songs WHERE album_id IS NULL")
    single_count = cur.fetchone()[0]
    assert single_count == 1, "Original single should still exist"
    cur.close()
    
    print("✓ Album conflicting with existing single correctly REJECTED")
    mydb.close()


def test_album_conflicts_with_song_from_previous_album():
    """
    Test Case 3: Album contains a song that conflicts with a song from a previous album
    Expected: Second album should be REJECTED
    """
    print("\n=== Test 3: Album Conflicts with Song from Previous Album ===")
    
    from music_db import clear_database, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    # First album
    albums1 = [
        ('First Album', 'Jazz', 'Artist C', '2018-05-20', ['Track 1', 'Track 2', 'Track 3'])
    ]
    rejected1 = load_albums(mydb, albums1)
    assert len(rejected1) == 0, "First album should be accepted"
    
    # Second album with overlapping song
    albums2 = [
        ('Second Album', 'Blues', 'Artist C', '2021-08-15', ['Track 4', 'Track 2', 'Track 5'])
    ]
    rejected2 = load_albums(mydb, albums2)
    
    # Should be rejected because 'Track 2' already exists in first album
    assert ('Second Album', 'Artist C') in rejected2, "Album with conflicting song should be rejected"
    
    # Verify only first album exists
    cur = mydb.cursor()
    cur.execute("SELECT COUNT(*) FROM Albums")
    album_count = cur.fetchone()[0]
    assert album_count == 1, "Only first album should exist"
    
    cur.execute("SELECT COUNT(*) FROM Songs")
    song_count = cur.fetchone()[0]
    assert song_count == 3, "Only songs from first album should exist"
    cur.close()
    
    print("✓ Album conflicting with previous album song correctly REJECTED")
    mydb.close()


def test_valid_album_insertion():
    """
    Test Case 4: Valid album with no conflicts
    Expected: Album should be ACCEPTED
    """
    print("\n=== Test 4: Valid Album Insertion ===")
    
    from music_db import clear_database, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    albums = [
        ('Valid Album', 'Pop', 'Artist D', '2022-12-01', ['Song 1', 'Song 2', 'Song 3'])
    ]
    
    rejected = load_albums(mydb, albums)
    
    # Should not be rejected
    assert len(rejected) == 0, "Valid album should not be rejected"
    
    # Verify album was inserted
    cur = mydb.cursor()
    cur.execute("SELECT COUNT(*) FROM Albums")
    album_count = cur.fetchone()[0]
    assert album_count == 1, "Album should be inserted"
    
    cur.execute("SELECT COUNT(*) FROM Songs")
    song_count = cur.fetchone()[0]
    assert song_count == 3, "All songs should be inserted"
    
    # Verify songs have correct album_id (not NULL)
    cur.execute("SELECT COUNT(*) FROM Songs WHERE album_id IS NOT NULL")
    album_songs = cur.fetchone()[0]
    assert album_songs == 3, "All songs should be linked to album"
    cur.close()
    
    print("✓ Valid album correctly ACCEPTED and inserted")
    mydb.close()


def test_multiple_albums_same_artist_no_conflicts():
    """
    Test Case 5: Multiple albums by same artist with no song conflicts
    Expected: All albums should be ACCEPTED
    """
    print("\n=== Test 5: Multiple Albums Same Artist, No Conflicts ===")
    
    from music_db import clear_database, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    albums = [
        ('Album One', 'Rock', 'Artist E', '2019-01-01', ['A1', 'A2', 'A3']),
        ('Album Two', 'Rock', 'Artist E', '2020-01-01', ['B1', 'B2', 'B3']),
        ('Album Three', 'Rock', 'Artist E', '2021-01-01', ['C1', 'C2', 'C3'])
    ]
    
    rejected = load_albums(mydb, albums)
    
    # None should be rejected
    assert len(rejected) == 0, "All albums should be accepted"
    
    # Verify all albums were inserted
    cur = mydb.cursor()
    cur.execute("SELECT COUNT(*) FROM Albums WHERE artist_id = (SELECT artist_id FROM Artists WHERE artist_name = 'Artist E')")
    album_count = cur.fetchone()[0]
    assert album_count == 3, "All three albums should be inserted"
    
    cur.execute("SELECT COUNT(*) FROM Songs")
    song_count = cur.fetchone()[0]
    assert song_count == 9, "All 9 songs should be inserted"
    cur.close()
    
    print("✓ Multiple albums by same artist correctly ACCEPTED")
    mydb.close()


def test_duplicate_album_name():
    """
    Test Case 6: Artist tries to add album with same name twice
    Expected: Second album should be REJECTED
    """
    print("\n=== Test 6: Duplicate Album Name ===")
    
    from music_db import clear_database, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    # First album
    albums1 = [
        ('Greatest Hits', 'Pop', 'Artist F', '2020-01-01', ['Hit 1', 'Hit 2'])
    ]
    rejected1 = load_albums(mydb, albums1)
    assert len(rejected1) == 0, "First album should be accepted"
    
    # Try to add album with same name
    albums2 = [
        ('Greatest Hits', 'Rock', 'Artist F', '2022-01-01', ['Hit 3', 'Hit 4'])
    ]
    rejected2 = load_albums(mydb, albums2)
    
    # Should be rejected
    assert ('Greatest Hits', 'Artist F') in rejected2, "Duplicate album name should be rejected"
    
    # Verify only one album exists
    cur = mydb.cursor()
    cur.execute("SELECT COUNT(*) FROM Albums")
    album_count = cur.fetchone()[0]
    assert album_count == 1, "Only first album should exist"
    cur.close()
    
    print("✓ Duplicate album name correctly REJECTED")
    mydb.close()


def test_case_insensitive_song_conflict():
    """
    Test Case 7: Case-insensitive song title conflict
    Expected: Album should be REJECTED (if MySQL collation is case-insensitive)
    """
    print("\n=== Test 7: Case-Insensitive Song Conflict ===")
    
    from music_db import clear_database, load_single_songs, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    # Add single with lowercase
    singles = [
        ('mysong', ('Pop',), 'Artist G', '2020-01-01')
    ]
    load_single_songs(mydb, singles)
    
    # Try to add album with different case
    albums = [
        ('Album', 'Rock', 'Artist G', '2021-01-01', ['MySong', 'Other Song'])
    ]
    rejected = load_albums(mydb, albums)
    
    # Should be rejected (assuming case-insensitive collation)
    assert ('Album', 'Artist G') in rejected, "Case-variant conflict should be rejected"
    
    print("✓ Case-insensitive conflict correctly handled")
    mydb.close()


def test_whitespace_trimming():
    """
    Test Case 8: Whitespace trimming in song titles
    Expected: Songs with extra whitespace should conflict if same after trimming
    """
    print("\n=== Test 8: Whitespace Trimming ===")
    
    from music_db import clear_database, load_single_songs, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    # Add single with extra whitespace
    singles = [
        ('  Spaced Song  ', ('Pop',), 'Artist H', '2020-01-01')
    ]
    load_single_songs(mydb, singles)
    
    # Try to add album with trimmed version
    albums = [
        ('Album', 'Rock', 'Artist H', '2021-01-01', ['Spaced Song', 'Another'])
    ]
    rejected = load_albums(mydb, albums)
    
    # Should be rejected because songs are same after trimming
    assert ('Album', 'Artist H') in rejected, "Trimmed conflict should be rejected"
    
    print("✓ Whitespace trimming correctly handled")
    mydb.close()


def test_empty_song_list():
    """
    Test Case 9: Album with empty song list
    Expected: Album should be ACCEPTED (edge case - album with no songs)
    """
    print("\n=== Test 9: Album with Empty Song List ===")
    
    from music_db import clear_database, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    albums = [
        ('Empty Album', 'Jazz', 'Artist I', '2021-01-01', [])
    ]
    
    rejected = load_albums(mydb, albums)
    
    # Should not be rejected
    assert len(rejected) == 0, "Album with empty song list should be accepted"
    
    # Verify album exists but has no songs
    cur = mydb.cursor()
    cur.execute("SELECT COUNT(*) FROM Albums")
    album_count = cur.fetchone()[0]
    assert album_count == 1, "Album should exist"
    
    cur.execute("SELECT COUNT(*) FROM Songs")
    song_count = cur.fetchone()[0]
    assert song_count == 0, "No songs should exist"
    cur.close()
    
    print("✓ Album with empty song list correctly handled")
    mydb.close()


def test_batch_albums_mixed_results():
    """
    Test Case 10: Batch loading with some valid and some invalid albums
    Expected: Only valid albums accepted, invalid ones rejected appropriately
    """
    print("\n=== Test 10: Batch Loading with Mixed Results ===")
    
    from music_db import clear_database, load_single_songs, load_albums
    
    mydb = setup_test_db()
    clear_database(mydb)
    
    # Add a single first
    singles = [
        ('Existing Single', ('Pop',), 'Artist J', '2019-01-01')
    ]
    load_single_songs(mydb, singles)
    
    # Batch load albums
    albums = [
        ('Valid Album 1', 'Rock', 'Artist J', '2020-01-01', ['New 1', 'New 2']),  # Valid
        ('Invalid - Dup Songs', 'Pop', 'Artist J', '2020-02-01', ['X', 'Y', 'X']),  # Internal dup
        ('Invalid - Conflicts', 'Jazz', 'Artist J', '2020-03-01', ['Existing Single', 'New 3']),  # Conflicts
        ('Valid Album 2', 'Blues', 'Artist K', '2020-04-01', ['K1', 'K2']),  # Valid (different artist)
    ]
    
    rejected = load_albums(mydb, albums)
    
    # Should reject exactly 2 albums
    assert len(rejected) == 2, f"Should reject 2 albums, rejected {len(rejected)}"
    assert ('Invalid - Dup Songs', 'Artist J') in rejected
    assert ('Invalid - Conflicts', 'Artist J') in rejected
    
    # Verify correct albums were inserted
    cur = mydb.cursor()
    cur.execute("SELECT COUNT(*) FROM Albums")
    album_count = cur.fetchone()[0]
    assert album_count == 2, "Should have 2 valid albums"
    
    cur.execute("SELECT COUNT(*) FROM Songs WHERE album_id IS NOT NULL")
    album_songs = cur.fetchone()[0]
    assert album_songs == 4, "Should have 4 songs in albums (2+2)"
    cur.close()
    
    print("✓ Batch loading with mixed results correctly handled")
    mydb.close()


def run_all_tests():
    """Run all test cases"""
    print("=" * 60)
    print("RUNNING COMPREHENSIVE TEST SUITE FOR load_albums")
    print("=" * 60)
    
    tests = [
        test_album_with_internal_duplicates,
        test_album_conflicts_with_existing_single,
        test_album_conflicts_with_song_from_previous_album,
        test_valid_album_insertion,
        test_multiple_albums_same_artist_no_conflicts,
        test_duplicate_album_name,
        test_case_insensitive_song_conflict,
        test_whitespace_trimming,
        test_empty_song_list,
        test_batch_albums_mixed_results,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            failed += 1
            print(f"✗ FAILED: {e}")
        except Exception as e:
            failed += 1
            print(f"✗ ERROR: {e}")
    
    print("\n" + "=" * 60)
    print(f"TEST RESULTS: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("=" * 60)
    
    if failed == 0:
        print("🎉 ALL TESTS PASSED!")
    else:
        print(f"⚠️  {failed} test(s) failed. Please review.")


if __name__ == "__main__":
    # Make sure to update setup_test_db() with your database credentials
    run_all_tests()