#!/usr/bin/env python3
"""
Audio Generation Module using ElevenLabs API
Generates audio files for horror narration with premium quality
"""

import os
import logging
import yaml
from datetime import datetime
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv

load_dotenv()

# Logger setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioGenerator:
    """Audio generation class using ElevenLabs API"""

    def __init__(self, config_path="config/horror_sources.yaml"):
        """
        Initialize AudioGenerator

        Args:
            config_path: str - Path to configuration file
        """
        # Load ElevenLabs API key
        api_key = os.getenv("ELEVENLABS_API_KEY")
        if not api_key:
            raise ValueError("ELEVENLABS_API_KEY is not set in environment variables")

        self.client = ElevenLabs(api_key=api_key)

        # Load configuration
        self.config = self.load_config(config_path)
        self.model = self.config['elevenlabs_tts']['model']
        self.voices = self.config['elevenlabs_tts']['voices']
        self.cache_dir = self.config['elevenlabs_tts']['cache_dir']
        self.file_extension = self.config['elevenlabs_tts']['file_extension']
        self.output_format = self.config['elevenlabs_tts'].get('output_format', 'mp3_44100_128')

        # Create audio directory
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
            logger.info(f"Created directory: {self.cache_dir}")

    def load_config(self, config_path):
        """
        Load configuration file

        Args:
            config_path: str - Path to configuration file

        Returns:
            dict: Configuration content
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return config
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {config_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            raise

    def check_server_availability(self):
        """
        Check if ElevenLabs API is accessible

        Returns:
            bool: True if accessible
        """
        try:
            # Try to get available voices to verify API connection
            self.client.voices.get_all()
            return True
        except Exception as e:
            logger.error(f"ElevenLabs API not accessible: {e}")
            return False

    def generate_cache_file_name(self, file_name_no_ext=None, extension=".mp3", subdir=None):
        """
        Generate audio file name

        Args:
            file_name_no_ext: str - File name without extension
            extension: str - File extension
            subdir: str - Subdirectory name (timestamp-based folder)

        Returns:
            str: Full file path
        """
        if file_name_no_ext is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_name_no_ext = f"audio_{timestamp}"

        file_name = f"{file_name_no_ext}{extension}"

        # If subdirectory is specified
        if subdir:
            target_dir = os.path.join(self.cache_dir, subdir)
            # Create subdirectory
            if not os.path.exists(target_dir):
                os.makedirs(target_dir)
                logger.info(f"Created subdirectory: {target_dir}")
            return os.path.join(target_dir, file_name)
        else:
            return os.path.join(self.cache_dir, file_name)

    def generate_audio(self, text, speaker_name, file_name_no_ext=None, subdir=None):
        """
        Generate audio file using ElevenLabs API

        Args:
            text: str - Text to convert to speech
            speaker_name: str - Speaker name (e.g., 'The Narrator')
            file_name_no_ext: str - File name without extension
            subdir: str - Subdirectory name (timestamp-based folder)

        Returns:
            str: Path to generated audio file, None on failure
        """
        file_name = self.generate_cache_file_name(file_name_no_ext, self.file_extension, subdir)

        # Get voice ID
        voice_id = self.voices.get(speaker_name)
        if voice_id is None:
            logger.error(f"Unknown speaker name: {speaker_name}")
            return None

        try:
            # Generate audio using ElevenLabs TTS
            audio = self.client.text_to_speech.convert(
                text=text,
                voice_id=voice_id,
                model_id=self.model,
                output_format=self.output_format
            )

            # Save audio file
            with open(file_name, 'wb') as f:
                for chunk in audio:
                    f.write(chunk)

            logger.info(f"Generated audio file: {file_name}")
            return file_name

        except Exception as e:
            logger.error(f"Error generating audio with ElevenLabs: {e}")
            return None

    def parse_script_and_generate_audio(self, script_content, script_file_name=None):
        """
        Parse script and generate audio files for each line

        Args:
            script_content: str - Script content
            script_file_name: str - Script file name (used as base for audio file names)

        Returns:
            list: List of generated audio file information
        """
        lines = script_content.split('\n')
        audio_files = []

        # Generate timestamp-based subdirectory name (YYYYMMDD_HHMMSS format)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        subdir = timestamp

        # Generate base name (timestamp)
        if script_file_name:
            base_name = os.path.splitext(os.path.basename(script_file_name))[0]
        else:
            base_name = f"script_{timestamp}"

        line_number = 0

        for line in lines:
            line = line.strip()

            # Skip empty lines
            if not line:
                continue

            # Separate speaker name and dialogue (split by colon)
            if ':' in line:
                parts = line.split(':', 1)
                if len(parts) == 2:
                    speaker = parts[0].strip()
                    dialogue = parts[1].strip()

                    # Check if speaker name is defined in config
                    if speaker not in self.voices:
                        logger.warning(f"Unknown speaker '{speaker}', skipping line")
                        continue

                    # Skip empty dialogue
                    if not dialogue or dialogue in ['', '[', ']']:
                        continue

                    # Generate file name (with sequential number)
                    line_number += 1
                    file_name = f"{base_name}_{line_number:03d}_{speaker.replace(' ', '_')}"

                    logger.info(f"Generating audio for: {speaker} - {dialogue[:30]}...")

                    # Generate audio file (pass speaker name and subdirectory)
                    audio_file = self.generate_audio(dialogue, speaker, file_name, subdir)

                    if audio_file:
                        # Data integrity check
                        audio_data = {
                            'speaker': speaker,
                            'dialogue': dialogue,
                            'file_path': audio_file
                        }
                        # Verify all required keys exist
                        if all(key in audio_data for key in ['speaker', 'dialogue', 'file_path']):
                            audio_files.append(audio_data)
                        else:
                            logger.error(f"Incomplete audio_data at line {line_number}: {audio_data}")
                    else:
                        logger.warning(f"Failed to generate audio for line {line_number}")

        logger.info(f"Generated {len(audio_files)} audio files")
        return audio_files


if __name__ == "__main__":
    # Test execution
    test_script = """
The Narrator: Good evening. Welcome to Midnight Horror Tales.
The Narrator: Tonight's story comes from a listener's real experience.
The Narrator: Have you ever felt watched in the dark?
The Narrator: Let's find out what happened that night.
"""

    generator = AudioGenerator()

    # Check API availability
    if generator.check_server_availability():
        print("✅ ElevenLabs API is accessible")

        # Generate audio files from script
        audio_files = generator.parse_script_and_generate_audio(test_script, "test_script")

        print(f"\n=== Generated {len(audio_files)} audio files ===")
        for audio in audio_files:
            print(f"{audio['speaker']}: {audio['file_path']}")
    else:
        print("❌ ElevenLabs API is not accessible. Please check your API key.")
