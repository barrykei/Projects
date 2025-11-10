#!/usr/bin/env python3
"""Command-line interface for AI EDM Music Generator with Suno AI."""

import asyncio
import argparse
import sys
from pathlib import Path

from src.app import EDMMusicGenerator
from src.errors import (
    SunoError,
    AuthenticationError,
    TrackGenerationError,
    TrackDownloadError,
    RateLimitError,
    ConfigurationError
)


async def create_track(args):
    """Create a single track."""
    generator = EDMMusicGenerator()
    try:
        await generator.initialize()
        track = await generator.create_track(
            genre=args.genre,
            bpm=args.bpm,
            key=args.key,
            scale=args.scale,
            mood=args.mood,
            energy=args.energy,
            custom_prompt=args.prompt,
            lyrics=args.lyrics,
            title=args.title,
            wait_for_completion=args.wait,
            download=args.download
        )
        print(f"\nTrack created successfully!")
        print(f"Track ID: {track.get('id')}")
        print(f"Title: {track.get('title')}")
        print(f"Genre: {track.get('genre')}")
        print(f"BPM: {track.get('bpm')}")
        print(f"Status: {track.get('status')}")
        if track.get('file_path'):
            print(f"File: {track.get('file_path')}")
        if track.get('error'):
            print(f"Warning: {track.get('error')}")
    except AuthenticationError as e:
        print(f"Authentication error: {e}", file=sys.stderr)
        print("Please check your credentials in .env file", file=sys.stderr)
        sys.exit(1)
    except TrackGenerationError as e:
        print(f"Track generation error: {e}", file=sys.stderr)
        sys.exit(1)
    except RateLimitError as e:
        print(f"Rate limit error: {e}", file=sys.stderr)
        print("Please wait and try again later", file=sys.stderr)
        sys.exit(1)
    except ConfigurationError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        await generator.close()


async def create_batch(args):
    """Create multiple tracks."""
    generator = EDMMusicGenerator()
    try:
        await generator.initialize()
        tracks = await generator.create_batch_tracks(
            genre=args.genre,
            count=args.count,
            bpm=args.bpm,
            mood=args.mood,
            energy=args.energy
        )
        print(f"\nCreated {len(tracks)} tracks successfully!")
        for track in tracks:
            status = track.get('status', 'unknown')
            print(f"  - {track.get('title')} (ID: {track.get('id')}) - Status: {status}")
    except AuthenticationError as e:
        print(f"Authentication error: {e}", file=sys.stderr)
        sys.exit(1)
    except ConfigurationError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error creating tracks: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        await generator.close()


def list_tracks(args):
    """List all tracks."""
    generator = EDMMusicGenerator()
    tracks = generator.list_tracks()
    
    if not tracks:
        print("No tracks found.")
        return
    
    print(f"\nFound {len(tracks)} tracks:\n")
    for track in tracks:
        print(f"ID: {track.get('id')}")
        print(f"Title: {track.get('title', 'N/A')}")
        print(f"Genre: {track.get('genre', 'N/A')}")
        print(f"BPM: {track.get('bpm', 'N/A')}")
        print(f"Status: {track.get('status', 'N/A')}")
        if track.get('file_exists'):
            print(f"File: {track.get('file_path')}")
        else:
            print("File: Not downloaded")
        print("-" * 50)


def show_track(args):
    """Show details of a specific track."""
    generator = EDMMusicGenerator()
    track = generator.get_track(args.track_id)
    
    if not track:
        print(f"Track {args.track_id} not found.")
        sys.exit(1)
    
    print(f"\nTrack Details:")
    print(f"ID: {track.get('id')}")
    print(f"Title: {track.get('title', 'N/A')}")
    print(f"Genre: {track.get('genre', 'N/A')}")
    print(f"BPM: {track.get('bpm', 'N/A')}")
    print(f"Key: {track.get('key', 'N/A')} {track.get('scale', 'N/A')}")
    print(f"Mood: {track.get('mood', 'N/A')}")
    print(f"Status: {track.get('status', 'N/A')}")
    print(f"Prompt: {track.get('prompt', 'N/A')}")
    if track.get('file_exists'):
        print(f"File: {track.get('file_path')}")
        print(f"File Size: {track.get('file_size', 0) / (1024*1024):.2f} MB")
    else:
        print("File: Not downloaded")
    if track.get('created_at'):
        print(f"Created: {track.get('created_at')}")


async def download_track(args):
    """Download a specific track."""
    generator = EDMMusicGenerator()
    try:
        await generator.initialize()
        path = await generator.download_track(args.track_id)
        if path:
            print(f"Track downloaded to: {path}")
        else:
            print(f"Failed to download track {args.track_id}")
            sys.exit(1)
    except TrackDownloadError as e:
        print(f"Download error: {e}", file=sys.stderr)
        sys.exit(1)
    except AuthenticationError as e:
        print(f"Authentication error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error downloading track: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        await generator.close()


def show_statistics(args):
    """Show statistics about generated tracks."""
    generator = EDMMusicGenerator()
    stats = generator.get_statistics()
    
    print("\nStatistics:")
    print(f"Total Tracks: {stats['total_tracks']}")
    print(f"Tracks with Files: {stats['tracks_with_files']}")
    print(f"Tracks without Files: {stats['tracks_without_files']}")
    print(f"Total File Size: {stats['total_file_size_mb']} MB")
    print(f"\nGenres:")
    for genre, count in stats['genres'].items():
        print(f"  {genre}: {count}")


def list_genres(args):
    """List available EDM genres."""
    generator = EDMMusicGenerator()
    genres = generator.get_available_genres()
    
    print("\nAvailable EDM Genres:")
    for genre in genres:
        print(f"  - {genre}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AI EDM Music Generator with Suno AI"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Create track command
    create_parser = subparsers.add_parser('create', help='Create a single track')
    create_parser.add_argument('--genre', default='progressive house',
                              help='EDM genre (default: progressive house)')
    create_parser.add_argument('--bpm', type=int, help='Beats per minute')
    create_parser.add_argument('--key', help='Musical key (e.g., C, D, E)')
    create_parser.add_argument('--scale', choices=['major', 'minor'],
                              help='Musical scale')
    create_parser.add_argument('--mood', help='Track mood')
    create_parser.add_argument('--energy', choices=['low', 'medium', 'high', 'extreme'],
                              help='Energy level')
    create_parser.add_argument('--prompt', help='Custom prompt text')
    create_parser.add_argument('--lyrics', help='Lyrics for the track')
    create_parser.add_argument('--title', help='Track title')
    create_parser.add_argument('--wait', action='store_true', default=True,
                              help='Wait for track generation to complete')
    create_parser.add_argument('--no-wait', dest='wait', action='store_false',
                              help='Do not wait for track generation')
    create_parser.add_argument('--download', action='store_true', default=True,
                              help='Download track when complete')
    create_parser.add_argument('--no-download', dest='download', action='store_false',
                              help='Do not download track')
    create_parser.set_defaults(func=create_track)
    
    # Create batch command
    batch_parser = subparsers.add_parser('batch', help='Create multiple tracks')
    batch_parser.add_argument('--count', type=int, default=5,
                             help='Number of tracks to create (default: 5)')
    batch_parser.add_argument('--genre', default='progressive house',
                             help='EDM genre (default: progressive house)')
    batch_parser.add_argument('--bpm', type=int, help='Beats per minute')
    batch_parser.add_argument('--mood', help='Track mood')
    batch_parser.add_argument('--energy', choices=['low', 'medium', 'high', 'extreme'],
                             help='Energy level')
    batch_parser.set_defaults(func=create_batch)
    
    # List tracks command
    list_parser = subparsers.add_parser('list', help='List all tracks')
    list_parser.set_defaults(func=list_tracks)
    
    # Show track command
    show_parser = subparsers.add_parser('show', help='Show track details')
    show_parser.add_argument('track_id', help='Track ID')
    show_parser.set_defaults(func=show_track)
    
    # Download track command
    download_parser = subparsers.add_parser('download', help='Download a track')
    download_parser.add_argument('track_id', help='Track ID')
    download_parser.set_defaults(func=download_track)
    
    # Statistics command
    stats_parser = subparsers.add_parser('stats', help='Show statistics')
    stats_parser.set_defaults(func=show_statistics)
    
    # List genres command
    genres_parser = subparsers.add_parser('genres', help='List available genres')
    genres_parser.set_defaults(func=list_genres)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    if asyncio.iscoroutinefunction(args.func):
        asyncio.run(args.func(args))
    else:
        args.func(args)


if __name__ == '__main__':
    main()

