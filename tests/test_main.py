"""Tests for main.py"""

import sys
from unittest.mock import MagicMock, patch

import pytest

import main as main_module
from main import main
from csv_manager import CSVManager
from downloader import YouTubeDownloader


class TestMainArgParsing:
    """Test argument parsing in main."""

    def test_main_with_no_args(self, capsys, temp_csv_path, temp_downloads_dir):
        """Test main with no arguments on empty CSV."""
        with patch('main.CSVManager') as mock_csv:
            mock_csv_instance = MagicMock()
            mock_csv_instance.read_songs.return_value = []
            mock_csv.return_value = mock_csv_instance
            
            with patch('sys.argv', ['main.py']):
                main()
            
            captured = capsys.readouterr()
            assert "No songs in CSV" in captured.out

    def test_main_validates_bitrate(self, capsys):
        """Test that invalid bitrate is rejected."""
        with patch('sys.argv', ['main.py', '--bitrate', '512']):
            with pytest.raises(SystemExit) as exc_info:
                main()
            
            assert exc_info.value.code == 1
            captured = capsys.readouterr()
            assert "Invalid bitrate" in captured.out

    def test_main_accepts_valid_bitrates(self):
        """Test that all valid bitrates are accepted."""
        valid_bitrates = ["128", "192", "256", "320"]
        
        for bitrate in valid_bitrates:
            with patch('main.CSVManager') as mock_csv:
                mock_csv_instance = MagicMock()
                mock_csv_instance.read_songs.return_value = []
                mock_csv.return_value = mock_csv_instance
                
                with patch('sys.argv', ['main.py', '--bitrate', bitrate]):
                    # Should not raise
                    main()


class TestMainAddCommand:
    """Test --add command."""

    @patch('main.YouTubeDownloader.get_video_title')
    @patch('main.CSVManager')
    def test_add_with_successful_title_fetch(self, mock_csv_class, mock_title):
        """Test --add command with successful title fetch."""
        mock_title.return_value = "Fetched Title"
        
        mock_csv_instance = MagicMock()
        mock_csv_instance.add_song.return_value = True
        mock_csv_class.return_value = mock_csv_instance
        
        with patch('sys.argv', ['main.py', '--add', 'https://youtube.com/watch?v=test']):
            main()
        
        mock_csv_instance.add_song.assert_called_once_with(
            'https://youtube.com/watch?v=test',
            'Fetched Title'
        )

    @patch('main.YouTubeDownloader.get_video_title')
    @patch('main.CSVManager')
    def test_add_with_failed_title_fetch(self, mock_csv_class, mock_title):
        """Test --add command when title fetch fails."""
        mock_title.return_value = None
        
        mock_csv_instance = MagicMock()
        mock_csv_instance.add_song.return_value = True
        mock_csv_class.return_value = mock_csv_instance
        
        with patch('sys.argv', ['main.py', '--add', 'https://youtube.com/watch?v=test']):
            main()
        
        # Should call with empty string when title fetch fails
        mock_csv_instance.add_song.assert_called_once_with(
            'https://youtube.com/watch?v=test',
            ''
        )

    @patch('main.CSVManager')
    def test_add_with_duplicate_url(self, mock_csv_class, capsys):
        """Test --add command with duplicate URL."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.add_song.return_value = False
        mock_csv_class.return_value = mock_csv_instance
        
        with patch('sys.argv', ['main.py', '--add', 'https://youtube.com/watch?v=test']):
            with patch('main.YouTubeDownloader.get_video_title', return_value='Title'):
                main()
        
        captured = capsys.readouterr()
        assert "Failed to add song" in captured.out


class TestMainAddWithNameCommand:
    """Test --add-with-name command."""

    @patch('main.CSVManager')
    def test_add_with_name_success(self, mock_csv_class, capsys):
        """Test --add-with-name command."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.add_song.return_value = True
        mock_csv_class.return_value = mock_csv_instance
        
        with patch('sys.argv', ['main.py', '--add-with-name', 'My Song', 'https://youtube.com/watch?v=test']):
            main()
        
        mock_csv_instance.add_song.assert_called_once_with(
            'https://youtube.com/watch?v=test',
            'My Song'
        )
        captured = capsys.readouterr()
        assert "added successfully" in captured.out

    @patch('main.CSVManager')
    def test_add_with_name_failure(self, mock_csv_class, capsys):
        """Test --add-with-name command failure."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.add_song.return_value = False
        mock_csv_class.return_value = mock_csv_instance
        
        with patch('sys.argv', ['main.py', '--add-with-name', 'My Song', 'https://youtube.com/watch?v=test']):
            main()
        
        captured = capsys.readouterr()
        assert "Failed to add song" in captured.out


class TestMainDryRun:
    """Test --dry-run command."""

    @patch('main.CSVManager')
    @patch('main.YouTubeDownloader')
    def test_dry_run_no_downloads(self, mock_downloader_class, mock_csv_class, capsys):
        """Test that --dry-run doesn't actually download."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.read_songs.return_value = [
            {'url': 'https://youtube.com/watch?v=test1', 'song_name': 'Song 1'},
            {'url': 'https://youtube.com/watch?v=test2', 'song_name': 'Song 2'}
        ]
        mock_csv_class.return_value = mock_csv_instance
        
        mock_downloader_instance = MagicMock()
        mock_downloader_instance.file_exists.return_value = False
        mock_downloader_class.return_value = mock_downloader_instance
        
        with patch('sys.argv', ['main.py', '--dry-run']):
            main()
        
        captured = capsys.readouterr()
        assert "DRY RUN" in captured.out
        # download method should not be called
        mock_downloader_instance.download.assert_not_called()

    @patch('main.CSVManager')
    @patch('main.YouTubeDownloader')
    def test_dry_run_shows_pending_songs(self, mock_downloader_class, mock_csv_class, capsys):
        """Test that --dry-run shows pending songs."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.read_songs.return_value = [
            {'url': 'https://youtube.com/watch?v=test1', 'song_name': 'Song 1'},
        ]
        mock_csv_class.return_value = mock_csv_instance
        
        mock_downloader_instance = MagicMock()
        mock_downloader_instance.file_exists.return_value = False
        mock_downloader_class.return_value = mock_downloader_instance
        
        with patch('sys.argv', ['main.py', '--dry-run']):
            main()
        
        captured = capsys.readouterr()
        assert "Would download" in captured.out


class TestMainCustomOutputDirectory:
    """Test --output command."""

    @patch('main.CSVManager')
    @patch('main.YouTubeDownloader')
    def test_custom_output_directory(self, mock_downloader_class, mock_csv_class):
        """Test that custom output directory is used."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.read_songs.return_value = []
        mock_csv_class.return_value = mock_csv_instance
        
        mock_downloader_class.return_value = MagicMock()
        
        with patch('sys.argv', ['main.py', '--output', 'custom_dir']):
            main()
        
        mock_downloader_class.assert_called_once()
        call_args = mock_downloader_class.call_args
        assert call_args[0][0] == 'custom_dir' or call_args[1].get('output_dir') == 'custom_dir'


class TestMainCustomCSVPath:
    """Test --csv command."""

    @patch('main.CSVManager')
    def test_custom_csv_path(self, mock_csv_class, temp_csv_path):
        """Test that custom CSV path is used."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.read_songs.return_value = []
        mock_csv_class.return_value = mock_csv_instance
        
        with patch('sys.argv', ['main.py', '--csv', temp_csv_path]):
            main()
        
        mock_csv_class.assert_called_once_with(temp_csv_path)


class TestMainDownloadBehavior:
    """Test download behavior in main."""

    @patch('main.CSVManager')
    @patch('main.YouTubeDownloader')
    def test_skips_already_downloaded_files(self, mock_downloader_class, mock_csv_class):
        """Test that already downloaded files are skipped."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.read_songs.return_value = [
            {'url': 'https://youtube.com/watch?v=test1', 'song_name': 'Song 1'},
            {'url': 'https://youtube.com/watch?v=test2', 'song_name': 'Song 2'}
        ]
        mock_csv_class.return_value = mock_csv_instance
        
        mock_downloader_instance = MagicMock()
        # First file exists, second doesn't
        mock_downloader_instance.file_exists.side_effect = [True, False]
        mock_downloader_instance.download.return_value = (True, "Downloaded", "Song 2")
        mock_downloader_class.return_value = mock_downloader_instance
        
        with patch('sys.argv', ['main.py']):
            main()
        
        # Should only download the second song
        assert mock_downloader_instance.download.call_count == 1

    @patch('main.CSVManager')
    @patch('main.YouTubeDownloader')
    def test_updates_csv_with_fetched_title(self, mock_downloader_class, mock_csv_class):
        """Test that CSV is updated with fetched title."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.read_songs.return_value = [
            {'url': 'https://youtube.com/watch?v=test1', 'song_name': ''}  # Empty name
        ]
        mock_csv_class.return_value = mock_csv_instance
        
        mock_downloader_instance = MagicMock()
        mock_downloader_instance.file_exists.return_value = False
        mock_downloader_instance.download.return_value = (True, "Downloaded", "Fetched Title")
        mock_downloader_class.return_value = mock_downloader_instance
        
        with patch('sys.argv', ['main.py']):
            main()
        
        # CSV should be updated with the fetched title
        mock_csv_instance.update_song_name.assert_called_once_with(
            'https://youtube.com/watch?v=test1',
            'Fetched Title'
        )

    @patch('main.CSVManager')
    @patch('main.YouTubeDownloader')
    def test_summary_statistics(self, mock_downloader_class, mock_csv_class, capsys):
        """Test that summary statistics are printed."""
        mock_csv_instance = MagicMock()
        mock_csv_instance.read_songs.return_value = [
            {'url': 'https://youtube.com/watch?v=test1', 'song_name': 'Song 1'},
            {'url': 'https://youtube.com/watch?v=test2', 'song_name': 'Song 2'},
            {'url': 'https://youtube.com/watch?v=test3', 'song_name': 'Song 3'}
        ]
        mock_csv_class.return_value = mock_csv_instance
        
        mock_downloader_instance = MagicMock()
        mock_downloader_instance.file_exists.return_value = False
        # First succeeds, second fails, third succeeds
        mock_downloader_instance.download.side_effect = [
            (True, "Downloaded", "Song 1"),
            (False, "Network error", "Song 2"),
            (True, "Downloaded", "Song 3")
        ]
        mock_downloader_class.return_value = mock_downloader_instance
        
        with patch('sys.argv', ['main.py']):
            main()
        
        captured = capsys.readouterr()
        assert "DOWNLOAD SUMMARY" in captured.out
        assert "Downloaded: 2" in captured.out
        assert "Failed: 1" in captured.out
