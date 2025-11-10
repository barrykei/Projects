"""Track downloading and management."""

import json
import time
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

from .config import TRACKS_DIR, METADATA_DIR


class TrackManager:
    """Manage tracks and metadata."""
    
    def __init__(self, tracks_dir: Path = None, metadata_dir: Path = None):
        """
        Initialize the track manager.
        
        Args:
            tracks_dir: Directory for storing tracks
            metadata_dir: Directory for storing metadata
        """
        self.tracks_dir = tracks_dir or TRACKS_DIR
        self.metadata_dir = metadata_dir or METADATA_DIR
        
        # Ensure directories exist
        self.tracks_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
    
    def save_metadata(self, track_id: str, metadata: Dict) -> Path:
        """
        Save track metadata to a JSON file.
        
        Args:
            track_id: Track ID
            metadata: Track metadata dictionary
        
        Returns:
            Path to metadata file
        """
        metadata_file = self.metadata_dir / f"{track_id}.json"
        
        # Add timestamp if not present
        if "saved_at" not in metadata:
            metadata["saved_at"] = datetime.now().isoformat()
        
        # Add track ID if not present
        if "id" not in metadata:
            metadata["id"] = track_id
        
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        return metadata_file
    
    def load_metadata(self, track_id: str) -> Optional[Dict]:
        """
        Load track metadata from a JSON file.
        
        Args:
            track_id: Track ID
        
        Returns:
            Metadata dictionary or None if not found
        """
        metadata_file = self.metadata_dir / f"{track_id}.json"
        
        if not metadata_file.exists():
            return None
        
        with open(metadata_file, 'r') as f:
            return json.load(f)
    
    def get_all_metadata(self) -> List[Dict]:
        """
        Get metadata for all tracks.
        
        Returns:
            List of metadata dictionaries
        """
        metadata_files = list(self.metadata_dir.glob("*.json"))
        metadata_list = []
        
        for metadata_file in metadata_files:
            try:
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                    metadata_list.append(metadata)
            except Exception as e:
                print(f"Error loading metadata from {metadata_file}: {e}")
        
        # Sort by creation time (newest first)
        metadata_list.sort(
            key=lambda x: x.get("created_at", x.get("saved_at", 0)),
            reverse=True
        )
        
        return metadata_list
    
    def update_metadata(self, track_id: str, updates: Dict) -> bool:
        """
        Update track metadata.
        
        Args:
            track_id: Track ID
            updates: Dictionary of updates to apply
        
        Returns:
            True if successful, False otherwise
        """
        metadata = self.load_metadata(track_id)
        if metadata is None:
            return False
        
        metadata.update(updates)
        metadata["updated_at"] = datetime.now().isoformat()
        
        self.save_metadata(track_id, metadata)
        return True
    
    def get_track_path(self, track_id: str, extension: str = "mp3") -> Path:
        """
        Get the expected path for a track file.
        
        Args:
            track_id: Track ID
            extension: File extension
        
        Returns:
            Path to track file
        """
        return self.tracks_dir / f"{track_id}.{extension}"
    
    def track_exists(self, track_id: str) -> bool:
        """
        Check if a track file exists.
        
        Args:
            track_id: Track ID
        
        Returns:
            True if track exists, False otherwise
        """
        # Check for common audio formats
        for ext in ["mp3", "wav", "m4a"]:
            track_path = self.get_track_path(track_id, ext)
            if track_path.exists():
                return True
        return False
    
    def get_track_info(self, track_id: str) -> Optional[Dict]:
        """
        Get complete track information including file status.
        
        Args:
            track_id: Track ID
        
        Returns:
            Dictionary with track information or None
        """
        metadata = self.load_metadata(track_id)
        if metadata is None:
            return None
        
        # Check if track file exists
        track_file = None
        for ext in ["mp3", "wav", "m4a"]:
            track_path = self.get_track_path(track_id, ext)
            if track_path.exists():
                track_file = track_path
                metadata["file_path"] = str(track_file)
                metadata["file_exists"] = True
                metadata["file_size"] = track_file.stat().st_size
                break
        
        if track_file is None:
            metadata["file_exists"] = False
        
        return metadata
    
    def list_tracks(self) -> List[Dict]:
        """
        List all tracks with their information.
        
        Returns:
            List of track information dictionaries
        """
        metadata_list = self.get_all_metadata()
        tracks = []
        
        for metadata in metadata_list:
            track_id = metadata.get("id")
            if track_id:
                track_info = self.get_track_info(track_id)
                if track_info:
                    tracks.append(track_info)
        
        return tracks
    
    def delete_track(self, track_id: str, delete_file: bool = True) -> bool:
        """
        Delete track metadata and optionally the track file.
        
        Args:
            track_id: Track ID
            delete_file: Whether to delete the track file
        
        Returns:
            True if successful, False otherwise
        """
        # Delete metadata file
        metadata_file = self.metadata_dir / f"{track_id}.json"
        if metadata_file.exists():
            metadata_file.unlink()
        
        # Delete track file if requested
        if delete_file:
            for ext in ["mp3", "wav", "m4a"]:
                track_path = self.get_track_path(track_id, ext)
                if track_path.exists():
                    track_path.unlink()
                    break
        
        return True
    
    def validate_track_file(self, track_path: Path) -> bool:
        """
        Validate that a track file exists and is not empty.
        
        Args:
            track_path: Path to track file
        
        Returns:
            True if valid, False otherwise
        """
        if not track_path.exists():
            return False
        
        if track_path.stat().st_size == 0:
            return False
        
        return True
    
    def get_statistics(self) -> Dict:
        """
        Get statistics about stored tracks.
        
        Returns:
            Dictionary with statistics
        """
        tracks = self.list_tracks()
        
        total_tracks = len(tracks)
        tracks_with_files = sum(1 for t in tracks if t.get("file_exists", False))
        total_file_size = sum(
            t.get("file_size", 0) for t in tracks if t.get("file_exists", False)
        )
        
        # Group by genre
        genres = {}
        for track in tracks:
            genre = track.get("genre", "unknown")
            genres[genre] = genres.get(genre, 0) + 1
        
        return {
            "total_tracks": total_tracks,
            "tracks_with_files": tracks_with_files,
            "tracks_without_files": total_tracks - tracks_with_files,
            "total_file_size": total_file_size,
            "total_file_size_mb": round(total_file_size / (1024 * 1024), 2),
            "genres": genres
        }

