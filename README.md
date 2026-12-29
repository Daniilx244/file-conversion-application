# Media Converter

An application for converting images, videos, and audio.  
Built with CustomTkinter + Pillow + FFmpeg.

## Features
- Image conversion (JPG, PNG, GIF, WEBP, HEIC, AVIF, etc.)
- Video conversion (MP4, MKV, AVI, MOV, WEBM, etc.)
- Audio conversion (MP3, WAV, FLAC, AAC, OGG, OPUS, etc.)
- Drag & drop files
- Batch conversion with progress
- Dark theme

## Installation

1. Clone the repository:
   git clone https://github.com/Daniilx244/file-conversion-application

2. Install dependencies:
   pip install customtkinter tkinterdnd2 pillow pillow-heif

3. Install FFmpeg into the folder:
   programs/ffmpeg/bin/

   Windows: download from https://www.gyan.dev/ffmpeg/builds/ and place ffmpeg.exe there

## Run
   python main.py

## Project structure
- main.py      — GUI (entry point)
- system.py    — conversion logic
- setting.py   — list of formats
- programs/ffmpeg/bin/ — FFmpeg binary

## Notes
- Images are converted via Pillow (FFmpeg not required)
- Video and audio require FFmpeg

## License
MIT
