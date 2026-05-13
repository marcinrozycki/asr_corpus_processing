from pydub import AudioSegment
from typing import Text
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve

def convert_audio_file(audio_file_path: Text, output_audio_path: Text) -> None:
    audio_file = AudioSegment.from_file(audio_file_path)
    audio_file.export(
        output_audio_path, format="mp3", bitrate="320k"
    )

def add_impulse_response(input_file_path: Text, output_file_path: Text, impulse_response_path: Text) -> None:
    signal, rate = sf.read(input_file_path)
    ir, _ =sf.read(impulse_response_path)
    convolved_signal = fftconvolve(signal, ir[:, 0], mode="full")
    normalized_signal = (convolved_signal / np.max(np.abs(convolved_signal)))
    sf.write(output_file_path, normalized_signal, rate)
