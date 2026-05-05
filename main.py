#!/usr/bin/env python3
"""YouTube to MP3 Downloader - Main script."""

import argparse
import sys
from pathlib import Path

from csv_manager import CSVManager
from downloader import YouTubeDownloader


def main():
    """Main entry point for the YouTube to MP3 downloader."""
    parser = argparse.ArgumentParser(
        description="Download YouTube songs to MP3 from a CSV database",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
CSV Format (url, song_name):
  - url: YouTube URL (required)
  - song_name: Optional. If empty, fetches title from YouTube automatically!
  The script automatically detects if files already exist on disk.

Examples:
  python main.py                    # Download all pending songs from CSV
  python main.py --bitrate 192      # Download with 192 kbps bitrate
  python main.py --csv data/songs.csv  # Use custom CSV location
  python main.py --add "https://youtube.com/watch?v=..."  # Just URL!
  python main.py --add-with-name "Song Name" "https://youtube.com/watch?v=..."
  python main.py --dry-run          # Show what would be downloaded
        """,
    )

    parser.add_argument(
        "--csv",
        default="data/songs.csv",
        help="Path to CSV database file (default: data/songs.csv)",
    )
    parser.add_argument(
        "--output",
        default="downloads",
        help="Directory to save MP3 files (default: downloads)",
    )
    parser.add_argument(
        "--bitrate",
        default="320",
        help="MP3 bitrate in kbps (default: 320, options: 128, 192, 256, 320)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be downloaded without actually downloading",
    )
    parser.add_argument(
        "--add",
        metavar="URL",
        help="Add a new song by URL only (title auto-fetched from YouTube)",
    )
    parser.add_argument(
        "--add-with-name",
        nargs=2,
        metavar=("SONG_NAME", "URL"),
        help="Add a new song with custom name",
    )

    args = parser.parse_args()

    # Validate bitrate
    valid_bitrates = ["128", "192", "256", "320"]
    if args.bitrate not in valid_bitrates:
        print(
            f"Error: Invalid bitrate '{args.bitrate}'. Must be one of: {', '.join(valid_bitrates)}"
        )
        sys.exit(1)

    # Initialize managers
    csv_manager = CSVManager(args.csv)
    downloader = YouTubeDownloader(args.output, args.bitrate)

    # Handle --add command (URL only)
    if args.add:
        url = args.add
        print(f"Adding song from URL: {url}")
        print("Fetching title from YouTube...")

        title = downloader.get_video_title(url)
        if title:
            print(f"Found: {title}")
        else:
            print("Could not fetch title. Adding with empty name.")
            title = ""

        if csv_manager.add_song(url, title):
            print("✓ Song added successfully to CSV")
        else:
            print("✗ Failed to add song")
        return

    # Handle --add-with-name command (with custom name)
    if args.add_with_name:
        song_name, url = args.add_with_name
        print(f"Adding song: {song_name}")
        if csv_manager.add_song(url, song_name):
            print("✓ Song added successfully to CSV")
        else:
            print("✗ Failed to add song")
        return

    # Get all songs from CSV
    all_songs = csv_manager.read_songs()

    if not all_songs:
        print("No songs in CSV. Add some with:")
        print("  python main.py --add 'https://youtube.com/watch?v=...'")
        print("Or with custom name:")
        print(
            "  python main.py --add-with-name 'Song Name' 'https://youtube.com/watch?v=...'"
        )
        return

    # Filter out already downloaded songs (or use title if song_name is empty)
    pending_songs = []
    for song in all_songs:
        # Use custom name if provided, otherwise use URL to fetch it
        song_name = song.get("song_name", "").strip()
        if not song_name:
            # Will be fetched during download
            song_name = None

        # Check if file exists (use provided name or rough check)
        if song_name and downloader.file_exists(song_name):
            continue

        pending_songs.append((song, song_name))

    if not pending_songs:
        print("All songs are already downloaded!")
        return

    print(f"Found {len(pending_songs)}/{len(all_songs)} pending song(s) to download")
    print(f"Bitrate: {args.bitrate} kbps")
    print(f"Output directory: {args.output}")
    print("-" * 60)

    if args.dry_run:
        print("DRY RUN - No files will be downloaded\n")

    downloaded_count = 0
    skipped_count = 0
    failed_count = 0

    for i, (song, song_name_hint) in enumerate(pending_songs, 1):
        url = song.get("url", "")

        # Use provided name or prepare to fetch it
        display_name = song_name_hint if song_name_hint else "Fetching title..."
        print(f"\n[{i}/{len(pending_songs)}] {display_name}")

        if args.dry_run:
            print(f"  ↳ Would download from: {url}")
            continue

        # Download the song (will auto-fetch title if needed)
        print(f"  ↳ Downloading from: {url}")
        success, message, final_name = downloader.download(url, song_name_hint)

        if success:
            print(f"  ✓ {message}")
            # Update CSV with the fetched title if it was empty
            if not song_name_hint and final_name:
                csv_manager.update_song_name(url, final_name)
            downloaded_count += 1
        else:
            print(f"  ✗ {message}")
            failed_count += 1

    # Summary
    print("\n" + "=" * 60)
    if args.dry_run:
        print(f"DRY RUN SUMMARY:")
        print(f"  Would download: {len(pending_songs)} song(s)")
    else:
        print(f"DOWNLOAD SUMMARY:")
        print(f"  Downloaded: {downloaded_count}")
        print(f"  Skipped (already exist): {skipped_count}")
        print(f"  Failed: {failed_count}")
    print("=" * 60)


if __name__ == "__main__":
    main()
