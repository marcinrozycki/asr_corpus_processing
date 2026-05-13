from pathlib import Path

from mutagen.flac import FLAC
from mutagen.mp3 import MP3
from mutagen.wave import WAVE
from typing import Dict, Text

def get_audio_params(audio_file_path: Text) -> Dict:
    match Path(audio_file_path).suffix:
        case ".flac":
            audio_file = FLAC(audio_file_path)
        case ".mp3":
            audio_file = MP3(audio_file_path)
        case ".wav":
            audio_file = WAVE(audio_file_path)
        case _:
            raise Exception("Unsupported audio file format")
    return {
        "sample_rate": audio_file.info.sample_rate,
        "channels": audio_file.info.channels,
        "bit_rate": audio_file.info.bitrate,
        "length": audio_file.info.length,
    }

