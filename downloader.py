import os
import subprocess
import json
from pathlib import Path
from typing import Optional, Tuple


class YouTubeDownloader:
    """Handles downloading and converting YouTube videos to MP3."""

    def __init__(self, output_dir: str = "downloads", bitrate: str = "320"):
        """Initialize downloader with output directory and bitrate.

        Args:
            output_dir: Directory to save MP3 files
            bitrate: Audio bitrate in kbps (default: 320)
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.bitrate = bitrate

    def get_video_title(self, url: str) -> Optional[str]:
        """Extract video title from YouTube using yt-dlp."""
        try:
            cmd = ["yt-dlp", "--print", "title", "--no-warnings", "--quiet", url]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

            if result.returncode == 0:
                title = result.stdout.strip()
                if title:
                    return title
        except Exception:
            pass

        return None

    def _get_output_filename(self, song_name: str) -> str:
        """Generate output filename from song name."""
        # Remove invalid filename characters and .mp3 extension if present
        safe_name = song_name.strip()
        if safe_name.endswith(".mp3"):
            safe_name = safe_name[:-4]
        safe_name = "".join(c for c in safe_name if c not in r'<>:"/\|?*')
        return f"{safe_name}.mp3"

    def file_exists(self, song_name: str) -> bool:
        """Check if the MP3 file already exists on disk."""
        filename = self._get_output_filename(song_name)
        filepath = self.output_dir / filename
        return filepath.exists()

    def download(
        self, url: str, song_name: Optional[str] = None
    ) -> Tuple[bool, str, Optional[str]]:
        """Download and convert YouTube video to MP3.

        Args:
            url: YouTube video URL
            song_name: Optional name for the song. If not provided, will be fetched from YouTube

        Returns:
            Tuple of (success: bool, message: str, final_song_name: Optional[str])
        """

        # If no song name provided, extract from YouTube
        if not song_name:
            song_name = self.get_video_title(url)
            if not song_name:
                return False, "Could not get video title from YouTube", None

        filename = self._get_output_filename(song_name)
        output_path = self.output_dir / filename

        try:
            # yt-dlp command to extract audio and convert to MP3
            cmd = [
                "yt-dlp",
                "-x",  # Extract audio only
                "--audio-format",
                "mp3",
                "--audio-quality",
                f"{self.bitrate}K",
                "--no-warnings",
                "--quiet",
                "--socket-timeout",
                "30",
                "--retries",
                "5",
                "--fragment-retries",
                "5",
                "-o",
                str(
                    output_path.with_suffix("")
                ),  # Remove .mp3 extension as yt-dlp adds it
                url,
            ]

            # Run download command
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=600  # 10 minute timeout
            )

            if result.returncode == 0:
                if output_path.exists():
                    file_size_mb = output_path.stat().st_size / (1024 * 1024)
                    return (
                        True,
                        f"Downloaded successfully ({file_size_mb:.2f} MB)",
                        song_name,
                    )
                else:
                    return False, "Download completed but file not found", song_name
            else:
                error_msg = result.stderr if result.stderr else result.stdout
                return False, f"Download failed: {error_msg[:200]}", song_name

        except subprocess.TimeoutExpired:
            return False, "Download timeout (exceeded 10 minutes)", song_name
        except FileNotFoundError:
            return (
                False,
                "yt-dlp not found. Make sure it's installed and in PATH",
                song_name,
            )
        except Exception as e:
            return False, f"Unexpected error: {str(e)[:200]}", song_name

    def get_file_path(self, song_name: str) -> Path:
        """Get the full path to the downloaded file."""
        filename = self._get_output_filename(song_name)
        return self.output_dir / filename
