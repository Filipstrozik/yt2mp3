import csv
import os
from pathlib import Path
from typing import List, Dict, Optional


class CSVManager:
    """Manages the songs CSV database."""
    
    def __init__(self, csv_path: str = "data/songs.csv"):
        """Initialize CSV manager with path to CSV file."""
        self.csv_path = Path(csv_path)
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Ensure CSV exists with headers
        if not self.csv_path.exists():
            self._create_csv()
    
    def _create_csv(self) -> None:
        """Create CSV file with headers if it doesn't exist."""
        with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['url', 'song_name'])
            writer.writeheader()
    
    def read_songs(self) -> List[Dict[str, str]]:
        """Read all songs from CSV file."""
        if not self.csv_path.exists():
            return []
        
        songs = []
        try:
            with open(self.csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row and row.get('url'):  # Only url is required
                        songs.append(row)
        except Exception as e:
            print(f"Error reading CSV: {e}")
        
        return songs
    
    def add_song(self, url: str, song_name: Optional[str] = None) -> bool:
        """Add a new song to the CSV.
        
        Args:
            url: YouTube URL (required)
            song_name: Optional song name. If not provided, will be fetched from YouTube
        
        Returns:
            bool: True if added successfully
        """
        try:
            songs = self.read_songs()
            
            # Check if URL already exists
            if any(s['url'] == url for s in songs):
                print(f"Song with URL {url} already exists in database.")
                return False
            
            songs.append({
                'url': url,
                'song_name': song_name or ''
            })
            
            self._write_songs(songs)
            return True
        except Exception as e:
            print(f"Error adding song: {e}")
            return False
    
    def update_song_name(self, url: str, song_name: str) -> bool:
        """Update the song name for a URL (used after auto-detection)."""
        try:
            songs = self.read_songs()
            updated = False
            
            for song in songs:
                if song['url'] == url:
                    song['song_name'] = song_name
                    updated = True
                    break
            
            if updated:
                self._write_songs(songs)
            
            return updated
        except Exception as e:
            print(f"Error updating song: {e}")
            return False
    
    def _write_songs(self, songs: List[Dict[str, str]]) -> None:
        """Write songs to CSV file."""
        with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['url', 'song_name'])
            writer.writeheader()
            writer.writerows(songs)
