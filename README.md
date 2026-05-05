# YouTube to MP3 Downloader

A powerful Python script that downloads YouTube music videos to high-quality MP3 files. Just provide URLs and the script handles everything—automatic title detection, duplicate checking, and batch processing included!

## Quick Start (30 seconds)

1. **Install:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Download songs:**
   ```bash
   python main.py
   ```

That's it! The `data/songs.csv` file contains your download list.

## Usage Examples

### Add and Download a Song (Easiest Way)

**Step 1: Add a YouTube URL**
```bash
python main.py --add "https://www.youtube.com/watch?v=4NRXx6U8ABQ"
```
The script automatically fetches the title and saves it to `data/songs.csv`.

**Step 2: Download it**
```bash
python main.py
```
Your MP3 will be saved to the `downloads/` directory!

### Other Common Tasks

**Preview what will download (without downloading):**
```bash
python main.py --dry-run
```

**Download with different audio quality:**
```bash
python main.py --bitrate 192
```
Valid options: 128, 192, 256, 320 kbps (default: 320)

**Add with a custom song name:**
```bash
python main.py --add-with-name "My Custom Name" "https://www.youtube.com/watch?v=..."
```

**Save downloads to a different folder:**
```bash
python main.py --output my_downloads
```

**View all available options:**
```bash
python main.py --help
```

## Features

- **Ultra-Simple CSV**: Just URLs - titles auto-fetched from YouTube! ✨
- **Auto-Title Detection**: YouTube title automatically becomes the filename
- **Automatic Duplicate Detection**: Checks if files already exist on disk automatically
- **Configurable Quality**: Choose MP3 bitrate (128, 192, 256, or 320 kbps)
- **Batch Processing**: Download multiple songs automatically
- **Dry-run Mode**: Preview what would be downloaded without actually downloading
- **Error Handling**: Graceful handling of invalid URLs, network errors, and file issues
- **Progress Tracking**: Clear feedback on download status and summary statistics

## Setup

### Prerequisites
- Python 3.13+
- ffmpeg (required by yt-dlp for audio conversion)

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd yt2mp3
   ```

2. **Create and activate virtual environment:**
   ```bash
   python3.13 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify ffmpeg is installed:**
   ```bash
   ffmpeg -version
   ```
   If not installed:
   - macOS: `brew install ffmpeg`
   - Ubuntu/Debian: `sudo apt-get install ffmpeg`
   - Windows: Download from https://ffmpeg.org/download.html

## CSV Format

The `data/songs.csv` file is simple - just two columns:

| Column | Description |
|--------|-------------|
| url | YouTube video URL (required) |
| song_name | Auto-detected title (optional, filled automatically) |

**Example:**
```csv
url,song_name
https://www.youtube.com/watch?v=4NRXx6U8ABQ,The Weeknd - Blinding Lights (Official Video)
https://www.youtube.com/watch?v=TUVcZfQe-Kw,
```

**How it works:**
- Add a URL with `--add`, title is fetched from YouTube and stored
- If `song_name` is empty, it will be fetched during download
- Filenames use the song_name (YouTube's original title)
- No need to manually update anything!

## Directory Structure

```
yt2mp3/
├── main.py              # Main script entry point
├── csv_manager.py       # CSV database management
├── downloader.py        # YouTube download logic
├── requirements.txt     # Python dependencies
├── data/
│   └── songs.csv        # Song database (just URLs!)
└── downloads/           # Downloaded MP3 files
```

## Examples

### Scenario 1: Quick Start - Just URLs

```bash
# Add a few songs with just URLs
python main.py --add "https://youtube.com/watch?v=4NRXx6U8ABQ"
python main.py --add "https://youtube.com/watch?v=TUVcZfQe-Kw"

# Preview what will download
python main.py --dry-run

# Download everything
python main.py
```

### Scenario 2: Download with custom settings

```bash
python main.py --bitrate 256 --output music_library
```

### Scenario 3: Manual CSV (advanced)

Edit `data/songs.csv` directly:
```csv
url,song_name
https://youtube.com/watch?v=ID1,
https://youtube.com/watch?v=ID2,Custom Song Name
```

## How It Works

1. **Add URL**: `python main.py --add "URL"`
   - Script fetches title from YouTube
   - Stores URL and title in CSV

2. **Download**: `python main.py`
   - Reads CSV URLs
   - Checks if file already exists on disk
   - Downloads missing songs using YouTube's title as filename
   - Automatically updates CSV with detected titles

3. **Auto-Detection**: If song_name is empty in CSV
   - Script fetches title during download
   - Saves it for next time
   - File uses the fetched title as filename

## File Naming

Downloaded files are named using the YouTube video title with `.mp3` extension.

Invalid filename characters are automatically removed.

## Duplicate Detection

The script automatically detects if a file already exists:
- Checks the downloads folder for matching filenames
- Skips files that already exist
- Shows "X/Y pending" to indicate how many new downloads are needed

## Troubleshooting

### Script is stuck or timing out
- Download timeout is 10 minutes per video
- Use `Ctrl+C` to stop
- Try a different URL

### "Could not get video title from YouTube"
- The URL might be invalid or the video restricted
- Try visiting the URL in your browser first
- Some videos may not allow title extraction

### "Precondition check failed" or "HTTP 400 Bad Request"
Try these solutions:

1. **Update yt-dlp:**
   ```bash
   pip install --upgrade yt-dlp
   ```

2. **Wait and retry:**
   - YouTube may temporarily block your IP
   - Try again in 10-30 minutes

3. **Use a VPN:**
   - YouTube may have region-based restrictions
   - Try connecting from a different region

4. **Check the video:**
   - Some videos have download restrictions
   - Try accessing in your browser first

5. **Keep yt-dlp updated:**
   - YouTube continuously blocks scrapers
   - Run updates regularly: `pip install --upgrade yt-dlp`

### "yt-dlp not found"
- Ensure dependencies are installed: `pip install -r requirements.txt`
- Check virtual environment is activated

### "ffmpeg not found"
- ffmpeg must be installed separately
- See Setup section for installation instructions

### Files keep re-downloading
- Ensure `song_name` in CSV matches the actual filename
- Run `python main.py --dry-run` to see what it thinks
- Check files actually exist in downloads folder

## Performance Notes

- Large files may take several minutes to download
- Downloads run sequentially (one at a time)
- Title fetching takes a few seconds per URL
- Each download has a 10-minute timeout
- Bitrate affects file size: 320 kbps files are larger than 128 kbps

## Dependencies

- `yt-dlp` - YouTube downloader
- `pydub` - Audio processing
- `moviepy` - Video to audio conversion

## License

This project uses `yt-dlp` which is licensed under the Unlicense.

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests to improve this project.
