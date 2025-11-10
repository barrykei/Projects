# Quick Start Guide

## Installation

1. **Run the setup script**:
```bash
./setup.sh
```

Or manually:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Create .env file
cp .env.example .env
# Edit .env and add your Suno AI credentials
```

## Configuration

1. **Edit `.env` file** and add your Suno AI credentials:
```
SUNO_EMAIL=your_email@example.com
SUNO_PASSWORD=your_password
```

**Important**: For commercial use and Spotify distribution, you need a **Pro or Premier subscription**.

## Usage Examples

### Create a single track:
```bash
python main.py create --genre "progressive house" --bpm 128 --mood "uplifting"
```

### Create multiple tracks:
```bash
python main.py batch --count 5 --genre "trance" --energy "high"
```

### List all tracks:
```bash
python main.py list
```

### Show track details:
```bash
python main.py show <track_id>
```

### Download a track:
```bash
python main.py download <track_id>
```

### Show statistics:
```bash
python main.py stats
```

### List available genres:
```bash
python main.py genres
```

## Available Genres

- progressive house
- trance
- techno
- dubstep
- house
- future bass
- hardstyle
- drum and bass

## Python API Example

```python
import asyncio
from src.app import EDMMusicGenerator

async def main():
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
    
    print(f"Track created: {track['id']}")
    print(f"Status: {track['status']}")
    
    await generator.close()

if __name__ == "__main__":
    asyncio.run(main())
```

## Troubleshooting

### Authentication Issues
- Verify your credentials in `.env` file
- Ensure you have an active Suno AI account
- Check if Suno AI requires additional authentication (2FA, etc.)

### Browser Issues
- Ensure Playwright is installed: `playwright install chromium`
- Try running with `HEADLESS=False` in `.env` to see what's happening
- Check if Suno AI's interface has changed

### Rate Limiting
- The application includes automatic rate limiting
- Increase `REQUEST_DELAY` in `.env` if you encounter rate limit errors
- Wait between batch operations

## Spotify Distribution

See the main README.md for detailed information about Spotify distribution.

## Support

For issues:
- Check the troubleshooting section in README.md
- Ensure you're using the latest version
- Check Suno AI's status and terms of service

