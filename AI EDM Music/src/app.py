"""Main application for EDM music generation with Suno AI."""

import asyncio
import time
from typing import Dict, Optional, List
from pathlib import Path

from .suno_client import SunoClient
from .edm_generator import EDMGenerator
from .track_manager import TrackManager
from .config import REQUEST_DELAY
from .errors import (
    SunoError,
    AuthenticationError,
    TrackGenerationError,
    TrackDownloadError,
    RateLimitError
)


class EDMMusicGenerator:
    """Main application for generating EDM music with Suno AI."""
    
    def __init__(self):
        """Initialize the EDM music generator."""
        self.edm_generator = EDMGenerator()
        self.track_manager = TrackManager()
        self.suno_client: Optional[SunoClient] = None
    
    async def initialize(self):
        """Initialize the Suno client."""
        self.suno_client = SunoClient()
        await self.suno_client.start()
        await self.suno_client.login()
    
    async def close(self):
        """Close the Suno client."""
        if self.suno_client:
            await self.suno_client.close()
    
    async def create_track(
        self,
        genre: str = "progressive house",
        bpm: Optional[int] = None,
        key: Optional[str] = None,
        scale: Optional[str] = None,
        mood: Optional[str] = None,
        energy: Optional[str] = None,
        custom_prompt: Optional[str] = None,
        lyrics: Optional[str] = None,
        title: Optional[str] = None,
        duration: Optional[int] = None,
        wait_for_completion: bool = True,
        download: bool = True
    ) -> Dict:
        """
        Create an EDM track.
        
        Args:
            genre: EDM subgenre
            bpm: Beats per minute
            key: Musical key
            scale: Musical scale (major/minor)
            mood: Track mood
            energy: Energy level
            custom_prompt: Custom prompt text
            lyrics: Optional lyrics
            title: Track title
            duration: Track duration in seconds
            wait_for_completion: Whether to wait for track generation to complete
            download: Whether to download the track when complete
        
        Returns:
            Dictionary with track information
        """
        if not self.suno_client:
            await self.initialize()
        
        # Generate prompt
        prompt_data = self.edm_generator.generate_prompt(
            genre=genre,
            bpm=bpm,
            key=key,
            scale=scale,
            mood=mood,
            energy=energy,
            custom_prompt=custom_prompt,
            lyrics=lyrics,
            duration=duration
        )
        
        # Use generated title if not provided
        if not title:
            title = f"{genre.title()} - {prompt_data['bpm']} BPM"
        
        # Create track with Suno
        print(f"Creating track: {title}")
        print(f"Prompt: {prompt_data['prompt']}")
        
        track_info = await self.suno_client.create_track(
            prompt=prompt_data['prompt'],
            lyrics=lyrics,
            title=title,
            custom_mode=True
        )
        
        # Combine prompt data with track info
        track_info.update(prompt_data)
        track_info['title'] = title
        
        # Generate a track ID if not provided
        if 'id' not in track_info:
            track_id = f"track_{int(time.time())}"
            track_info['id'] = track_id
        
        # Save metadata
        self.track_manager.save_metadata(track_info['id'], track_info)
        
        # Wait for completion if requested
        if wait_for_completion:
            try:
                print("Waiting for track generation to complete...")
                completed = await self.suno_client.wait_for_track_completion(
                    track_info['id'],
                    max_wait_time=600  # 10 minutes max
                )
                
                if completed:
                    track_info['status'] = 'completed'
                    print("Track generation completed!")
                    
                    # Update metadata
                    self.track_manager.update_metadata(track_info['id'], {
                        'status': 'completed',
                        'completed_at': time.time()
                    })
                    
                    # Download if requested
                    if download:
                        try:
                            print("Downloading track...")
                            download_path = await self.suno_client.download_track(
                                track_info['id'],
                                self.track_manager.tracks_dir
                            )
                            
                            if download_path:
                                track_info['file_path'] = str(download_path)
                                self.track_manager.update_metadata(track_info['id'], {
                                    'file_path': str(download_path),
                                    'downloaded_at': time.time()
                                })
                                print(f"Track downloaded to: {download_path}")
                            else:
                                print("Warning: Download returned None")
                                track_info['status'] = 'completed_no_download'
                        except TrackDownloadError as e:
                            print(f"Error downloading track: {e}")
                            track_info['status'] = 'completed_download_failed'
                            track_info['download_error'] = str(e)
                else:
                    track_info['status'] = 'timeout'
                    print("Track generation timed out")
            except TrackGenerationError as e:
                print(f"Track generation error: {e}")
                track_info['status'] = 'failed'
                track_info['error'] = str(e)
                self.track_manager.update_metadata(track_info['id'], {
                    'status': 'failed',
                    'error': str(e)
                })
        else:
            print("Track generation started. Check status later.")
        
        return track_info
    
    async def create_batch_tracks(
        self,
        genre: str = "progressive house",
        count: int = 5,
        **kwargs
    ) -> List[Dict]:
        """
        Create multiple tracks in batch.
        
        Args:
            genre: EDM subgenre
            count: Number of tracks to create
            **kwargs: Additional parameters for create_track
        
        Returns:
            List of track information dictionaries
        """
        if not self.suno_client:
            await self.initialize()
        
        tracks = []
        failed_count = 0
        
        for i in range(count):
            print(f"\nCreating track {i + 1}/{count}")
            
            try:
                track = await self.create_track(genre=genre, **kwargs)
                tracks.append(track)
                
                # Wait between requests to avoid rate limiting
                if i < count - 1:
                    print(f"Waiting {REQUEST_DELAY} seconds before next track...")
                    await asyncio.sleep(REQUEST_DELAY)
                    
            except (TrackGenerationError, AuthenticationError, RateLimitError) as e:
                print(f"Error creating track {i + 1}: {e}")
                failed_count += 1
                # For rate limit errors, wait longer before retrying
                if isinstance(e, RateLimitError):
                    print(f"Rate limit hit. Waiting {REQUEST_DELAY * 2} seconds...")
                    await asyncio.sleep(REQUEST_DELAY * 2)
                elif i < count - 1:
                    await asyncio.sleep(REQUEST_DELAY)
                continue
            except Exception as e:
                print(f"Unexpected error creating track {i + 1}: {e}")
                failed_count += 1
                if i < count - 1:
                    await asyncio.sleep(REQUEST_DELAY)
                continue
        
        print(f"\nBatch complete: {len(tracks)} tracks created, {failed_count} failed")
        return tracks
    
    def list_tracks(self) -> List[Dict]:
        """List all generated tracks."""
        return self.track_manager.list_tracks()
    
    def get_track(self, track_id: str) -> Optional[Dict]:
        """Get information about a specific track."""
        return self.track_manager.get_track_info(track_id)
    
    def get_statistics(self) -> Dict:
        """Get statistics about generated tracks."""
        return self.track_manager.get_statistics()
    
    async def download_track(self, track_id: str) -> Optional[Path]:
        """
        Download a specific track.
        
        Args:
            track_id: Track ID
        
        Returns:
            Path to downloaded file if successful
        """
        if not self.suno_client:
            await self.initialize()
        
        return await self.suno_client.download_track(
            track_id,
            self.track_manager.tracks_dir
        )
    
    def get_available_genres(self) -> List[str]:
        """Get list of available EDM genres."""
        return self.edm_generator.get_available_genres()

