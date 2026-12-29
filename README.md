# Media Converter

Приложение для конвертации изображений, видео и аудио. 
Написано на CustomTkinter + Pillow + FFmpeg.

## Возможности
- Конвертация изображений (JPG, PNG, GIF, WEBP, HEIC, AVIF и др.)
- Конвертация видео (MP4, MKV, AVI, MOV, WEBM и др.)
- Конвертация аудио (MP3, WAV, FLAC, AAC, OGG, OPUS и др.)
- Drag & drop файлов
- Пакетная конвертация с прогрессом
- Тёмная тема

## Установка

1. Клонировать репозиторий:
   git clone https://github.com/Daniilx244/file-conversion-application

2. Установить зависимости:
   pip install customtkinter tkinterdnd2 pillow pillow-heif

3. Установить FFmpeg в папку:
   programs/ffmpeg/bin/

   Windows: скачать с https://www.gyan.dev/ffmpeg/builds/ и положить ffmpeg.exe

## Запуск
   python main.py

## Структура
- main.py      — интерфейс (исполняемый файл)
- system.py    — логика конвертации
- setting.py   — список форматов
- programs/ffmpeg/bin/ — бинарник FFmpeg

## Примечание
- Изображения конвертируются через Pillow (FFmpeg не нужен)
- Видео и аудио требуют FFmpeg

## Лицензия
MIT
