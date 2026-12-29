'''
Install FFmpeg and place the files in this directory (programs/ffmpeg/)
'''

ALL_FORMATS = {
    "images": [
        "jpg", "jpeg", "png", "gif", "bmp",
        "webp", "tiff", "tif", "ico",
        "heic", "heif", "avif",
    ],

    "videos": [
        "mp4", "mkv", "avi", "mov", "wmv",
        "flv", "webm", "m4v", "mpg", "mpeg",
        "3gp", "3g2", "ts", "mts", "m2ts",
        "vob", "ogv", "rm", "rmvb", "asf",
        "divx", "f4v",
    ],

    "audio": [
        "mp3", "wav", "flac", "aac", "ogg",
        "oga", "wma", "m4a", "opus", "aiff",
        "aif", "alac", "ape", "mid", "midi",
        "amr",
    ],
}