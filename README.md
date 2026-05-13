# ASR Data processing
Simple scripts designed to process [LibriSpeech ASR Corpus](https://www.openslr.org/12).
## Features
Scripts can generate 2 types of corpora:
* Regular 
  * Converts recordings to MP3
  * Collects recordings params
  * Parses transcriptions
  * Creates metadata file
* Convoluted
  * Additionally, adds specified impulse response to simulate room

## Requirements
Specified in `pyproject.toml`

### Dependencies installation
`uv pip install -r pyproject.toml`

## Usage
`python ./scripts/process_data_corpus_py -i <root_of_corpus> -o <output_path> -r <impulse_response_path>`

Examples:  
root_of_corpus - `./source_corpus/LibriSpeech/`  
output_path - `./output_corpus/`  
impulse_response_path - `./impulse_responses/RubyRoom.wav` 

## Included media
[LibriSpeech ASR Corpus sample](https://openslr.trmal.net/resources/12/dev-clean.tar.gz).  
[Impulse responses sample from Voxengo](https://www.voxengo.com/files/impulses/IMreverbs.zip)