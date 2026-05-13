import argparse
from dataclasses import dataclass
from pathlib import Path

from pandas import DataFrame

from audio_metadata import get_audio_params
from audio_processing import convert_audio_file, add_impulse_response
import pandas as pd
import re

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()

@dataclass
class SessionMetadata:
    corpus_name: str
    speaker_id: str
    session_id: str

def process_audio_files(audio_files, output_path, session_metadata):
    recordings_data = []
    for recording in audio_files:
        recording_params = get_audio_params(recording)
        recording_metadata = {
            "file_id": recording.stem,
            "file_path": "/".join([session_metadata.speaker_id, session_metadata.session_id, recording.stem + ".mp3"]),
        }
        recording_metadata.update(recording_params)
        recordings_data.append(recording_metadata)

        output_path.mkdir(parents=True, exist_ok=True)
        output_recording_path =  output_path /(recording.stem + ".mp3")

        convert_audio_file(recording, output_recording_path)
    return pd.DataFrame(recordings_data)

def process_conv_recordings(audio_files, output_path, session_metadata, impulse_response_path):
    recordings_data = []
    for recording in audio_files:
        output_path.mkdir(parents=True, exist_ok=True)
        output_convolved_path = output_path / (recording.stem + ".mp3")
        add_impulse_response(recording, output_convolved_path, impulse_response_path)

        recording_params = get_audio_params(output_convolved_path)
        recording_metadata = {
            "file_id": recording.stem,
            "file_path": "/".join([session_metadata.speaker_id, session_metadata.session_id, recording.stem + ".mp3"]),
            "impulse_response": Path(impulse_response_path).stem
        }
        recording_metadata.update(recording_params)
        recordings_data.append(recording_metadata)
    return pd.DataFrame(recordings_data)

def parse_transcriptions(transcriptions_path):
    pattern = re.compile(r"^(?P<file_id>[0-9-]+)\s+(?P<transcription>.+)$")
    transcriptions = []
    with open(transcriptions_path) as transcriptions_file:
        for line in transcriptions_file:
            match = pattern.match(line.strip().lower())
            if match:
                transcriptions.append(match.groupdict())
    return pd.DataFrame(transcriptions)


def process_corpus(input_path, output_path, impulse_response_path=None):
    input_root = Path(input_path)
    corpus_type_paths = input_root.iterdir()
    for corpus_type in corpus_type_paths:
        corpus_name = corpus_type.stem
        logger.info("Processing corpus type %s", corpus_name)
        speakers_paths = corpus_type.iterdir()
        for speaker_path in speakers_paths:
            speaker_id = speaker_path.stem
            logger.info("Processing speaker %s", speaker_id)
            sessions = speaker_path.iterdir()
            for session in sessions:
                session_id = session.stem
                logger.info("Processing session %s", session_id)
                audio_files =list(session.glob("*.flac"))
                transcription = session.glob("*.txt")
                session_metadata = SessionMetadata(corpus_name, speaker_id, session_id)
                parsed_transcriptions = parse_transcriptions(list(transcription)[0])

                logger.info("Creating regular corpus...")
                create_regular_corpus(audio_files, output_path, parsed_transcriptions, session_metadata)

                if impulse_response_path:
                    logger.info("Creating convoluted corpus...")
                    create_convoluted_corpus(audio_files, impulse_response_path, output_path, parsed_transcriptions,
                                             session_metadata)


def create_convoluted_corpus(audio_files: list[Path], impulse_response_path, output_path,
                             parsed_transcriptions: DataFrame, session_metadata: SessionMetadata):
    conv_session_output_path = Path(
        output_path) / f"{session_metadata.corpus_name}_{Path(impulse_response_path).stem}" / session_metadata.speaker_id / (
                                   session_metadata.session_id)
    conv_recs_data = process_conv_recordings(audio_files, conv_session_output_path, session_metadata,
                                             impulse_response_path)
    conf_session_data_df = pd.merge(conv_recs_data, parsed_transcriptions, on="file_id", how="left")
    conv_session_output_file = conv_session_output_path.with_suffix(".csv")
    conf_session_data_df.to_csv(conv_session_output_file, index=False)


def create_regular_corpus(audio_files: list[Path], output_path, parsed_transcriptions: DataFrame,
                          session_metadata: SessionMetadata):
    output_dir = Path(
        output_path) / session_metadata.corpus_name / session_metadata.speaker_id / session_metadata.session_id
    recordings_data = process_audio_files(audio_files, output_dir, session_metadata)

    session_data_df = pd.merge(recordings_data, parsed_transcriptions, on="file_id", how="left")
    session_output_file = output_dir.with_suffix(".csv")
    session_data_df.to_csv(session_output_file, index=False)

def parse_args():
    parser = argparse.ArgumentParser(description="Create ASR corpus.")

    parser.add_argument("-i", "--input_path", required=True, help="Path to raw corpus.")
    parser.add_argument("-o", "--output_path", required=True, help="Output path of processed corpus.")
    parser.add_argument("-r", "--impulse_response_path", required=False, help="Path to impulse response file.")
    return parser.parse_args()

if __name__ == '__main__':
    args = parse_args()
    process_corpus(
        args.input_path,
        args.output_path,
        args.impulse_response_path
    )