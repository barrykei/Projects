# AI EDM Music Generator with Suno AI

A Python application that automates Suno AI's web interface to generate EDM (Electronic Dance Music) tracks programmatically. The application supports multiple EDM subgenres, customizable parameters, and provides guidance for Spotify distribution.

## Features

- 🎵 Generate EDM tracks in various subgenres (progressive house, trance, techno, dubstep, etc.)
- 🎹 Customizable parameters (BPM, key, scale, mood, energy level)
- 📥 Automatic track downloading and management
- 📊 Metadata storage and organization
- 🎯 Batch track generation
- 📈 Statistics and tracking
- 🎧 Spotify distribution guidance

## Prerequisites

- Python 3.9 or higher
- Suno AI account (Pro or Premier subscription required for commercial use/Spotify distribution)
- Playwright browser automation library

## Installation

1. **Clone the repository** (or navigate to the project directory):
```bash
cd /Users/barryomatsu/Projects
```

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Install Playwright browsers**:
```bash
playwright install chromium
```

4. **Set up environment variables**:
```bash
cp .env.example .env
```

Edit `.env` and add your Suno AI credentials:
```
SUNO_EMAIL=your_email@example.com
SUNO_PASSWORD=your_password
```

## Usage

### Command Line Interface

#### Create a single track:
```bash
python main.py create --genre "progressive house" --bpm 128 --mood "uplifting"
```

#### Create multiple tracks:
```bash
python main.py batch --count 5 --genre "trance" --energy "high"
```

#### List all tracks:
```bash
python main.py list
```

#### Show track details:
```bash
python main.py show <track_id>
```

#### Download a track:
```bash
python main.py download <track_id>
```

#### Show statistics:
```bash
python main.py stats
```

#### List available genres:
```bash
python main.py genres
```

### Python API

```python
from src.app import EDMMusicGenerator

# Initialize generator
generator = EDMMusicGenerator()
await generator.initialize()

# Create a track
track = await generator.create_track(
    genre="progressive house",
    bpm=128,
    mood="uplifting",
    energy="high",
    title="My EDM Track"
)

# List tracks
tracks = generator.list_tracks()

# Get statistics
stats = generator.get_statistics()

# Close generator
await generator.close()
```

## Available EDM Genres

- Progressive House
- Trance
- Techno
- Dubstep
- House
- Future Bass
- Hardstyle
- Drum and Bass

## Configuration

Edit `.env` file to customize:

- `TRACKS_DIR`: Directory for storing tracks (default: `tracks`)
- `METADATA_DIR`: Directory for storing metadata (default: `metadata`)
- `DEFAULT_BPM`: Default BPM (default: `128`)
- `DEFAULT_GENRE`: Default genre (default: `progressive house`)
- `MAX_RETRIES`: Maximum retry attempts (default: `3`)
- `REQUEST_DELAY`: Delay between requests in seconds (default: `5`)
- `HEADLESS`: Run browser in headless mode (default: `False`)

## Spotify Distribution

### Commercial Rights Requirement

To publish your AI-generated music on Spotify and other streaming platforms, you **must** have a Suno AI **Pro or Premier subscription**. The commercial license remains valid even if you cancel your subscription later, as long as the music was created while you were subscribed.

### Distribution Steps

1. **Ensure Commercial Rights**:
   - Subscribe to Suno AI Pro or Premier plan
   - Create your tracks while subscribed
   - Keep copies of your invoices as proof of ownership

2. **Prepare Your Tracks**:
   - Download high-quality audio files (WAV or MP3)
   - Ensure tracks meet audio quality standards
   - Prepare metadata (title, artist name, genre, BPM)
   - Create cover art (required by distributors)

3. **Choose a Distribution Service**:
   - **DistroKid**: Popular, affordable, fast distribution
   - **TuneCore**: Good for independent artists
   - **CD Baby**: Established service with good support
   - **Spotify for Artists**: Direct upload (if available in your region)

4. **Upload to Distributor**:
   - Create an account with your chosen distributor
   - Upload your track files
   - Fill in metadata (title, artist, genre, release date)
   - Upload cover art
   - Select streaming platforms (Spotify, Apple Music, etc.)
   - Pay distribution fees (if applicable)

5. **Legal Compliance**:
   - Ensure you own 100% of the material
   - Don't use copyrighted lyrics or content without permission
   - Be aware that some distributors may have policies regarding AI-generated content
   - Keep documentation of your ownership (invoices, subscription records)

### Important Considerations

- **Copyright**: While you own the music created with Suno AI (with Pro/Premier subscription), copyright laws around AI-generated content are still evolving
- **Quality Control**: Ensure tracks meet audio quality standards before distribution
- **Metadata**: Accurate metadata is crucial for discoverability on streaming platforms
- **Cover Art**: Most distributors require cover art (typically 3000x3000 pixels)
- **ISRC Codes**: Distributors typically assign ISRC codes automatically
- **Royalties**: You'll receive royalties from streaming platforms through your distributor

### Distribution Service APIs

Some distributors offer APIs for programmatic upload:

- **DistroKid API**: Available for automated distribution
- **TuneCore API**: Available for developers
- **CD Baby API**: Limited API access

Check each service's documentation for API integration details.

## Project Structure

```
.
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── suno_client.py         # Browser automation for Suno AI
│   ├── edm_generator.py       # EDM prompt generation
│   ├── track_manager.py       # Track management and metadata
│   └── app.py                 # Main application
├── tracks/                    # Downloaded tracks
├── metadata/                  # Track metadata JSON files
├── .env                       # Environment variables
├── requirements.txt           # Python dependencies
├── README.md                  # This file
└── main.py                    # CLI entry point
```

## Troubleshooting

### Authentication Issues

- Verify your Suno AI credentials in `.env`
- Ensure you have an active Suno AI account
- Check if Suno AI requires additional authentication (2FA, etc.)

### Browser Automation Issues

- Ensure Playwright is properly installed: `playwright install chromium`
- Try running with `HEADLESS=False` to see what's happening
- Check if Suno AI's interface has changed (selectors may need updating)

### Track Generation Issues

- Respect rate limits (use `REQUEST_DELAY` in configuration)
- Check your Suno AI subscription limits
- Ensure you have sufficient credits/quota

### Download Issues

- Verify track generation completed successfully
- Check network connectivity
- Ensure sufficient disk space

## Limitations

- Browser automation may break if Suno AI's interface changes
- Rate limiting: Respect Suno AI's usage limits
- Commercial rights: Requires Pro/Premier subscription
- Legal: Copyright laws around AI-generated content are evolving

## Contributing

This project uses browser automation to interact with Suno AI's web interface. If Suno AI releases an official API, the implementation should be updated to use it instead.

## License

This project is provided as-is for educational and personal use. Ensure you comply with Suno AI's terms of service and applicable laws when using this software.

## Disclaimer

- This tool automates interactions with Suno AI's web interface
- Use responsibly and respect Suno AI's terms of service
- Commercial use requires a Pro/Premier subscription
- Copyright laws around AI-generated content are still evolving
- The authors are not responsible for any legal issues arising from use of this software

## Support

For issues related to:
- **This tool**: Check the troubleshooting section or open an issue
- **Suno AI**: Contact Suno AI support
- **Distribution**: Contact your chosen distribution service

## Resources

- [Suno AI Documentation](https://docs.sunoai.art)
- [Suno AI Website](https://suno.com)
- [DistroKid](https://distrokid.com)
- [TuneCore](https://www.tunecore.com)
- [CD Baby](https://www.cdbaby.com)
- [Spotify for Artists](https://artists.spotify.com)

