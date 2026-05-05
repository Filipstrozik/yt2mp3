"""Tests for downloader.py"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from downloader import YouTubeDownloader


class TestYouTubeDownloaderInit:
    """Test YouTubeDownloader initialization."""

    def test_init_creates_output_directory(self, temp_downloads_dir):
        """Test that __init__ creates output directory."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        assert Path(temp_downloads_dir).exists()

    def test_init_default_bitrate(self, temp_downloads_dir):
        """Test that default bitrate is 320."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        assert downloader.bitrate == "320"

    def test_init_custom_bitrate(self, temp_downloads_dir):
        """Test initialization with custom bitrate."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir, bitrate="192")
        assert downloader.bitrate == "192"

    def test_output_dir_is_path_object(self, temp_downloads_dir):
        """Test that output_dir is converted to Path object."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        assert isinstance(downloader.output_dir, Path)


class TestGetOutputFilename:
    """Test _get_output_filename method."""

    def test_basic_filename(self, temp_downloads_dir):
        """Test generating basic filename."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        filename = downloader._get_output_filename("My Song")
        assert filename == "My Song.mp3"

    def test_removes_invalid_characters(self, temp_downloads_dir):
        """Test that invalid filename characters are removed."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        filename = downloader._get_output_filename('Song with <invalid> "chars"')
        assert filename == "Song with invalid chars.mp3"

    def test_removes_mp3_extension_if_present(self, temp_downloads_dir):
        """Test that .mp3 extension is removed if already present."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        filename = downloader._get_output_filename("My Song.mp3")
        assert filename == "My Song.mp3"
        # Should not double-add extension

    def test_strips_whitespace(self, temp_downloads_dir):
        """Test that whitespace is stripped."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        filename = downloader._get_output_filename("  My Song  ")
        assert filename == "My Song.mp3"

    def test_removes_all_invalid_chars(self, temp_downloads_dir):
        """Test removal of all invalid characters."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        filename = downloader._get_output_filename('Test<>:"/\\|?*')
        assert '<' not in filename and '>' not in filename
        assert ':' not in filename and '/' not in filename
        assert '"' not in filename and '\\' not in filename
        assert '|' not in filename and '?' not in filename
        assert '*' not in filename


class TestFileExists:
    """Test file_exists method."""

    def test_file_exists_returns_false_when_not_present(self, temp_downloads_dir):
        """Test that file_exists returns False for non-existent file."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        assert downloader.file_exists("Non Existent Song") is False

    def test_file_exists_returns_true_when_present(self, temp_downloads_dir):
        """Test that file_exists returns True for existing file."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        
        # Create a test file
        test_file = Path(temp_downloads_dir) / "Test Song.mp3"
        test_file.touch()
        
        assert downloader.file_exists("Test Song") is True

    def test_file_exists_handles_invalid_characters(self, temp_downloads_dir):
        """Test that file_exists handles invalid filename characters."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        
        # Create a file with cleaned name
        test_file = Path(temp_downloads_dir) / "Clean Name.mp3"
        test_file.touch()
        
        # Check with uncleaned name
        assert downloader.file_exists('Clean "Name"') is True


class TestGetVideoTitle:
    """Test get_video_title method."""

    @patch('downloader.subprocess.run')
    def test_get_video_title_success(self, mock_run, temp_downloads_dir):
        """Test successful title extraction."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="Test Song Title\n"
        )
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        title = downloader.get_video_title("https://youtube.com/watch?v=test")
        
        assert title == "Test Song Title"
        mock_run.assert_called_once()

    @patch('downloader.subprocess.run')
    def test_get_video_title_command_failure(self, mock_run, temp_downloads_dir):
        """Test that None is returned on command failure."""
        mock_run.return_value = MagicMock(returncode=1)
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        title = downloader.get_video_title("https://youtube.com/watch?v=invalid")
        
        assert title is None

    @patch('downloader.subprocess.run')
    def test_get_video_title_empty_response(self, mock_run, temp_downloads_dir):
        """Test handling of empty response."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=""
        )
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        title = downloader.get_video_title("https://youtube.com/watch?v=test")
        
        assert title is None

    @patch('downloader.subprocess.run')
    def test_get_video_title_exception_handling(self, mock_run, temp_downloads_dir):
        """Test exception handling."""
        mock_run.side_effect = Exception("Test error")
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        title = downloader.get_video_title("https://youtube.com/watch?v=test")
        
        assert title is None

    @patch('downloader.subprocess.run')
    def test_get_video_title_strips_whitespace(self, mock_run, temp_downloads_dir):
        """Test that returned title is stripped of whitespace."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="  Title with spaces  \n"
        )
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        title = downloader.get_video_title("https://youtube.com/watch?v=test")
        
        assert title == "Title with spaces"


class TestDownload:
    """Test download method."""

    @patch('downloader.subprocess.run')
    @patch.object(YouTubeDownloader, 'get_video_title')
    def test_download_with_provided_name(self, mock_title, mock_run, temp_downloads_dir):
        """Test download with provided song name."""
        mock_run.return_value = MagicMock(returncode=0)
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        
        # Create the file that would be created by yt-dlp
        test_file = Path(temp_downloads_dir) / "Test Song.mp3"
        test_file.touch()
        
        success, message, final_name = downloader.download(
            "https://youtube.com/watch?v=test",
            "Test Song"
        )
        
        assert success is True
        assert "Downloaded successfully" in message
        assert final_name == "Test Song"
        mock_title.assert_not_called()

    @patch('downloader.subprocess.run')
    @patch.object(YouTubeDownloader, 'get_video_title')
    def test_download_fetches_title_if_not_provided(self, mock_title, mock_run, temp_downloads_dir):
        """Test that title is fetched if not provided."""
        mock_title.return_value = "Fetched Song Title"
        mock_run.return_value = MagicMock(returncode=0)
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        
        # Create the file
        test_file = Path(temp_downloads_dir) / "Fetched Song Title.mp3"
        test_file.touch()
        
        success, message, final_name = downloader.download(
            "https://youtube.com/watch?v=test"
        )
        
        assert success is True
        assert final_name == "Fetched Song Title"
        mock_title.assert_called_once()

    @patch('downloader.subprocess.run')
    @patch.object(YouTubeDownloader, 'get_video_title')
    def test_download_no_title_returns_false(self, mock_title, mock_run, temp_downloads_dir):
        """Test that download returns False when title cannot be fetched."""
        mock_title.return_value = None
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        success, message, final_name = downloader.download(
            "https://youtube.com/watch?v=invalid"
        )
        
        assert success is False
        assert "Could not get video title" in message
        assert final_name is None

    @patch('downloader.subprocess.run')
    def test_download_command_failure(self, mock_run, temp_downloads_dir):
        """Test handling of download command failure."""
        mock_run.return_value = MagicMock(
            returncode=1,
            stderr="Download error"
        )
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        success, message, final_name = downloader.download(
            "https://youtube.com/watch?v=test",
            "Test Song"
        )
        
        assert success is False
        assert "Download failed" in message
        assert final_name == "Test Song"

    @patch('downloader.subprocess.run')
    def test_download_timeout(self, mock_run, temp_downloads_dir):
        """Test handling of download timeout."""
        import subprocess
        mock_run.side_effect = subprocess.TimeoutExpired("cmd", 600)
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        success, message, final_name = downloader.download(
            "https://youtube.com/watch?v=test",
            "Test Song"
        )
        
        assert success is False
        assert "timeout" in message.lower()

    @patch('downloader.subprocess.run')
    def test_download_ytdlp_not_found(self, mock_run, temp_downloads_dir):
        """Test handling when yt-dlp is not found."""
        mock_run.side_effect = FileNotFoundError()
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        success, message, final_name = downloader.download(
            "https://youtube.com/watch?v=test",
            "Test Song"
        )
        
        assert success is False
        assert "yt-dlp not found" in message

    @patch('downloader.subprocess.run')
    def test_download_generic_exception(self, mock_run, temp_downloads_dir):
        """Test handling of generic exceptions."""
        mock_run.side_effect = Exception("Unexpected error")
        
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        success, message, final_name = downloader.download(
            "https://youtube.com/watch?v=test",
            "Test Song"
        )
        
        assert success is False
        assert "Unexpected error" in message


class TestGetFilePath:
    """Test get_file_path method."""

    def test_get_file_path_returns_correct_path(self, temp_downloads_dir):
        """Test that get_file_path returns correct path."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        path = downloader.get_file_path("Test Song")
        
        assert path == Path(temp_downloads_dir) / "Test Song.mp3"

    def test_get_file_path_cleans_filename(self, temp_downloads_dir):
        """Test that get_file_path cleans filename."""
        downloader = YouTubeDownloader(output_dir=temp_downloads_dir)
        path = downloader.get_file_path('Test "Song" <Bad>')
        
        expected = Path(temp_downloads_dir) / "Test Song Bad.mp3"
        assert path == expected
