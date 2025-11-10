"""EDM prompt templates and generator for various subgenres."""

from typing import Optional, Dict, List
import random


class EDMGenerator:
    """Generate EDM-specific prompts for Suno AI."""
    
    # EDM Subgenres and their characteristics
    EDM_GENRES = {
        "progressive house": {
            "bpm_range": (125, 132),
            "moods": ["uplifting", "energetic", "euphoric", "emotional"],
            "instruments": ["synthesizers", "piano", "drums", "bass"],
            "characteristics": ["build-ups", "breakdowns", "melodic leads", "driving basslines"]
        },
        "trance": {
            "bpm_range": (128, 140),
            "moods": ["uplifting", "euphoric", "transcendent", "emotional"],
            "instruments": ["synthesizers", "piano", "strings", "drums"],
            "characteristics": ["long builds", "anthemic melodies", "atmospheric pads", "rolling basslines"]
        },
        "techno": {
            "bpm_range": (125, 140),
            "moods": ["dark", "driving", "minimal", "energetic"],
            "instruments": ["synthesizers", "drum machines", "percussion"],
            "characteristics": ["repetitive rhythms", "minimal melodies", "heavy bass", "industrial sounds"]
        },
        "dubstep": {
            "bpm_range": (140, 150),
            "moods": ["aggressive", "intense", "powerful", "energetic"],
            "instruments": ["synthesizers", "wobble bass", "drums", "samples"],
            "characteristics": ["wobble bass", "heavy drops", "syncopated rhythms", "distorted sounds"]
        },
        "house": {
            "bpm_range": (120, 130),
            "moods": ["groovy", "funky", "uplifting", "danceable"],
            "instruments": ["synthesizers", "piano", "drums", "bass"],
            "characteristics": ["four-on-the-floor beat", "repetitive hooks", "soulful elements", "groovy basslines"]
        },
        "future bass": {
            "bpm_range": (140, 160),
            "moods": ["emotional", "melodic", "energetic", "uplifting"],
            "instruments": ["synthesizers", "piano", "drums", "vocal chops"],
            "characteristics": ["super saws", "vocal chops", "melodic drops", "emotional builds"]
        },
        "hardstyle": {
            "bpm_range": (140, 150),
            "moods": ["intense", "powerful", "energetic", "aggressive"],
            "instruments": ["synthesizers", "distorted kicks", "drums"],
            "characteristics": ["reverse bass", "distorted kicks", "melodic leads", "hard kicks"]
        },
        "drum and bass": {
            "bpm_range": (165, 185),
            "moods": ["intense", "energetic", "driving", "powerful"],
            "instruments": ["synthesizers", "drums", "bass", "samples"],
            "characteristics": ["fast breakbeats", "heavy basslines", "atmospheric pads", "complex rhythms"]
        }
    }
    
    # Musical keys
    KEYS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    SCALES = ["major", "minor"]
    
    # Energy levels
    ENERGY_LEVELS = {
        "low": ["chill", "relaxed", "ambient", "downtempo"],
        "medium": ["moderate", "balanced", "groovy", "steady"],
        "high": ["energetic", "intense", "powerful", "driving"],
        "extreme": ["aggressive", "explosive", "relentless", "overwhelming"]
    }
    
    def __init__(self):
        """Initialize the EDM generator."""
        self.genre_info = self.EDM_GENRES
    
    def generate_prompt(
        self,
        genre: str = "progressive house",
        bpm: Optional[int] = None,
        key: Optional[str] = None,
        scale: Optional[str] = None,
        mood: Optional[str] = None,
        energy: Optional[str] = None,
        custom_prompt: Optional[str] = None,
        lyrics: Optional[str] = None,
        duration: Optional[int] = None
    ) -> Dict[str, any]:
        """
        Generate an EDM prompt for Suno AI.
        
        Args:
            genre: EDM subgenre (default: "progressive house")
            bpm: Beats per minute (if None, uses genre default range)
            key: Musical key (if None, randomly selected)
            scale: Musical scale - major or minor (if None, randomly selected)
            mood: Specific mood (if None, uses genre default or randomly selected)
            energy: Energy level - low, medium, high, extreme (if None, uses genre default)
            custom_prompt: Custom text prompt to add
            lyrics: Optional lyrics for the track
            duration: Track duration in seconds (optional)
        
        Returns:
            Dictionary containing prompt information and metadata
        """
        # Validate genre
        if genre.lower() not in self.genre_info:
            available = ", ".join(self.genre_info.keys())
            raise ValueError(f"Invalid genre: {genre}. Available genres: {available}")
        
        genre_data = self.genre_info[genre.lower()]
        
        # Determine BPM
        if bpm is None:
            bpm = random.randint(*genre_data["bpm_range"])
        
        # Determine key and scale
        if key is None:
            key = random.choice(self.KEYS)
        if scale is None:
            scale = random.choice(self.SCALES)
        
        # Determine mood
        if mood is None:
            if energy:
                energy_desc = random.choice(self.ENERGY_LEVELS.get(energy.lower(), genre_data["moods"]))
                mood = energy_desc
            else:
                mood = random.choice(genre_data["moods"])
        
        # Build prompt components
        prompt_parts = []
        
        # Genre and style
        prompt_parts.append(f"{genre} track")
        
        # BPM
        prompt_parts.append(f"{bpm} BPM")
        
        # Key and scale
        prompt_parts.append(f"{key} {scale}")
        
        # Mood
        prompt_parts.append(mood)
        
        # Characteristics
        characteristics = random.sample(genre_data["characteristics"], 
                                      min(2, len(genre_data["characteristics"])))
        prompt_parts.extend(characteristics)
        
        # Instruments
        instruments = random.sample(genre_data["instruments"], 
                                  min(3, len(genre_data["instruments"])))
        prompt_parts.append("featuring " + ", ".join(instruments))
        
        # Custom prompt addition
        if custom_prompt:
            prompt_parts.append(custom_prompt)
        
        # Combine into final prompt
        prompt = ", ".join(prompt_parts)
        
        # Build metadata
        metadata = {
            "genre": genre,
            "bpm": bpm,
            "key": key,
            "scale": scale,
            "mood": mood,
            "energy": energy,
            "prompt": prompt,
            "lyrics": lyrics,
            "duration": duration,
            "instruments": instruments,
            "characteristics": characteristics
        }
        
        return metadata
    
    def generate_batch_prompts(
        self,
        genre: str = "progressive house",
        count: int = 5,
        **kwargs
    ) -> List[Dict[str, any]]:
        """
        Generate multiple prompts with variations.
        
        Args:
            genre: EDM subgenre
            count: Number of prompts to generate
            **kwargs: Additional parameters passed to generate_prompt
        
        Returns:
            List of prompt dictionaries
        """
        prompts = []
        for _ in range(count):
            prompt = self.generate_prompt(genre=genre, **kwargs)
            prompts.append(prompt)
        return prompts
    
    def get_available_genres(self) -> List[str]:
        """Get list of available EDM genres."""
        return list(self.EDM_GENRES.keys())
    
    def get_genre_info(self, genre: str) -> Dict:
        """Get information about a specific genre."""
        if genre.lower() not in self.genre_info:
            raise ValueError(f"Invalid genre: {genre}")
        return self.genre_info[genre.lower()]

