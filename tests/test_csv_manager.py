"""Tests for csv_manager.py"""

import csv
from pathlib import Path

import pytest

from csv_manager import CSVManager


class TestCSVManagerInit:
    """Test CSVManager initialization."""

    def test_init_creates_directory(self, temp_csv_path):
        """Test that __init__ creates parent directories if they don't exist."""
        manager = CSVManager(temp_csv_path)
        assert Path(temp_csv_path).parent.exists()

    def test_init_creates_csv_file(self, temp_csv_path):
        """Test that __init__ creates CSV file with headers."""
        manager = CSVManager(temp_csv_path)
        assert Path(temp_csv_path).exists()

    def test_csv_has_correct_headers(self, temp_csv_path):
        """Test that CSV file has correct headers."""
        manager = CSVManager(temp_csv_path)
        with open(temp_csv_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            headers = next(reader)
            assert headers == ['url', 'song_name']

    def test_init_with_existing_csv(self, temp_csv_path):
        """Test that __init__ doesn't overwrite existing CSV."""
        # Create initial CSV
        manager1 = CSVManager(temp_csv_path)
        manager1.add_song("https://youtube.com/watch?v=test1", "Song 1")
        
        # Initialize again
        manager2 = CSVManager(temp_csv_path)
        songs = manager2.read_songs()
        assert len(songs) == 1
        assert songs[0]['url'] == "https://youtube.com/watch?v=test1"


class TestReadSongs:
    """Test read_songs method."""

    def test_read_songs_empty_csv(self, temp_csv_path):
        """Test reading from empty CSV returns empty list."""
        manager = CSVManager(temp_csv_path)
        songs = manager.read_songs()
        assert songs == []

    def test_read_songs_with_data(self, temp_csv_path):
        """Test reading songs from CSV with data."""
        manager = CSVManager(temp_csv_path)
        manager.add_song("https://youtube.com/watch?v=test1", "Song 1")
        manager.add_song("https://youtube.com/watch?v=test2", "Song 2")
        
        songs = manager.read_songs()
        assert len(songs) == 2
        assert songs[0]['url'] == "https://youtube.com/watch?v=test1"
        assert songs[0]['song_name'] == "Song 1"
        assert songs[1]['url'] == "https://youtube.com/watch?v=test2"
        assert songs[1]['song_name'] == "Song 2"

    def test_read_songs_with_empty_song_name(self, temp_csv_path):
        """Test reading songs with empty song_name field."""
        manager = CSVManager(temp_csv_path)
        manager.add_song("https://youtube.com/watch?v=test1")
        
        songs = manager.read_songs()
        assert len(songs) == 1
        assert songs[0]['url'] == "https://youtube.com/watch?v=test1"
        assert songs[0]['song_name'] == ""

    def test_read_songs_nonexistent_file(self, temp_dir):
        """Test reading from non-existent CSV file."""
        csv_path = str(temp_dir / "nonexistent.csv")
        manager = CSVManager.__new__(CSVManager)
        manager.csv_path = Path(csv_path)
        
        songs = manager.read_songs()
        assert songs == []


class TestAddSong:
    """Test add_song method."""

    def test_add_song_with_url_only(self, temp_csv_path):
        """Test adding a song with URL only."""
        manager = CSVManager(temp_csv_path)
        result = manager.add_song("https://youtube.com/watch?v=test1")
        
        assert result is True
        songs = manager.read_songs()
        assert len(songs) == 1
        assert songs[0]['url'] == "https://youtube.com/watch?v=test1"
        assert songs[0]['song_name'] == ""

    def test_add_song_with_name(self, temp_csv_path):
        """Test adding a song with URL and name."""
        manager = CSVManager(temp_csv_path)
        result = manager.add_song("https://youtube.com/watch?v=test1", "My Song")
        
        assert result is True
        songs = manager.read_songs()
        assert len(songs) == 1
        assert songs[0]['url'] == "https://youtube.com/watch?v=test1"
        assert songs[0]['song_name'] == "My Song"

    def test_add_duplicate_url(self, temp_csv_path):
        """Test that duplicate URLs are rejected."""
        manager = CSVManager(temp_csv_path)
        result1 = manager.add_song("https://youtube.com/watch?v=test1", "Song 1")
        result2 = manager.add_song("https://youtube.com/watch?v=test1", "Song 1 Duplicate")
        
        assert result1 is True
        assert result2 is False
        songs = manager.read_songs()
        assert len(songs) == 1

    def test_add_multiple_songs(self, temp_csv_path):
        """Test adding multiple different songs."""
        manager = CSVManager(temp_csv_path)
        manager.add_song("https://youtube.com/watch?v=test1", "Song 1")
        manager.add_song("https://youtube.com/watch?v=test2", "Song 2")
        manager.add_song("https://youtube.com/watch?v=test3", "Song 3")
        
        songs = manager.read_songs()
        assert len(songs) == 3
        assert songs[2]['song_name'] == "Song 3"


class TestUpdateSongName:
    """Test update_song_name method."""

    def test_update_existing_song_name(self, temp_csv_path):
        """Test updating name of existing song."""
        manager = CSVManager(temp_csv_path)
        manager.add_song("https://youtube.com/watch?v=test1", "Original Name")
        result = manager.update_song_name("https://youtube.com/watch?v=test1", "Updated Name")
        
        assert result is True
        songs = manager.read_songs()
        assert songs[0]['song_name'] == "Updated Name"

    def test_update_nonexistent_song(self, temp_csv_path):
        """Test updating name of non-existent song returns False."""
        manager = CSVManager(temp_csv_path)
        manager.add_song("https://youtube.com/watch?v=test1", "Song 1")
        result = manager.update_song_name("https://youtube.com/watch?v=nonexistent", "New Name")
        
        assert result is False

    def test_update_empty_to_name(self, temp_csv_path):
        """Test updating empty song name."""
        manager = CSVManager(temp_csv_path)
        manager.add_song("https://youtube.com/watch?v=test1")  # No name
        result = manager.update_song_name("https://youtube.com/watch?v=test1", "Fetched Title")
        
        assert result is True
        songs = manager.read_songs()
        assert songs[0]['song_name'] == "Fetched Title"

    def test_update_multiple_songs_only_updates_target(self, temp_csv_path):
        """Test that updating one song doesn't affect others."""
        manager = CSVManager(temp_csv_path)
        manager.add_song("https://youtube.com/watch?v=test1", "Song 1")
        manager.add_song("https://youtube.com/watch?v=test2", "Song 2")
        manager.update_song_name("https://youtube.com/watch?v=test1", "Updated Song 1")
        
        songs = manager.read_songs()
        assert songs[0]['song_name'] == "Updated Song 1"
        assert songs[1]['song_name'] == "Song 2"


class TestCSVPersistence:
    """Test CSV persistence across manager instances."""

    def test_data_persists_between_instances(self, temp_csv_path):
        """Test that data persists when creating new manager instance."""
        manager1 = CSVManager(temp_csv_path)
        manager1.add_song("https://youtube.com/watch?v=test1", "Song 1")
        
        manager2 = CSVManager(temp_csv_path)
        songs = manager2.read_songs()
        
        assert len(songs) == 1
        assert songs[0]['song_name'] == "Song 1"

    def test_update_persists_between_instances(self, temp_csv_path):
        """Test that updates persist between instances."""
        manager1 = CSVManager(temp_csv_path)
        manager1.add_song("https://youtube.com/watch?v=test1", "Original")
        manager1.update_song_name("https://youtube.com/watch?v=test1", "Updated")
        
        manager2 = CSVManager(temp_csv_path)
        songs = manager2.read_songs()
        
        assert songs[0]['song_name'] == "Updated"
