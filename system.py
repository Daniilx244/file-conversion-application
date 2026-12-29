
from __future__ import annotations
import subprocess
from pathlib import Path
from PIL import Image
from pillow_heif import register_heif_opener
from setting import ALL_FORMATS

register_heif_opener()

BASE_DIR = Path(__file__).resolve().parent
PROGRAMS_DIR = BASE_DIR / "programs"

FFMPEG = PROGRAMS_DIR / "ffmpeg" / "bin" / "ffmpeg.exe"

_ALL_EXTS = {
    ext.lower().lstrip(".")
    for group in ALL_FORMATS.values()
    for ext in group
}

class Convertation:
    def __init__(
        self,
        path: str,
        output_dir: str | None = None,
    ):
        self.path = str(Path(path).resolve())

        if not Path(self.path).is_file():
            raise FileNotFoundError(f"Файл не найден: {self.path}")

        self.name = str(Path(self.path).with_suffix(""))
        self.ext = Path(self.path).suffix.lstrip(".").lower()

        self.output_dir = (
            Path(output_dir).resolve()
            if output_dir
            else Path(self.path).parent
        )

        self.output_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _check_ffmpeg() -> str:
        if not FFMPEG.is_file():
            raise FileNotFoundError(
                f"FFmpeg не найден: {FFMPEG}"
            )

        return str(FFMPEG)

    def _validate_ext(self, ext: str) -> None:
        ext = ext.lower().lstrip(".")

        if ext not in _ALL_EXTS:
            raise ValueError(
                f"Неподдерживаемое расширение: {ext}"
            )

    def _target_path(self, target_ext: str) -> Path:
        base_name = Path(self.name).name
        return self.output_dir / f"{base_name}.{target_ext}"

    def _update(self, new_path: Path, target_ext: str) -> None:
        self.path = str(new_path)
        self.name = str(new_path.with_suffix(""))
        self.ext = target_ext.lower()

    # ==========================================
    # PILLOW — КОНВЕРТАЦИЯ БЕЗ EXE
    # ==========================================

    def _convert_pil(
        self,
        target_ext: str,
        pil_format: str,
        ignore_exts: tuple,
        rgb_only: bool = False,
        **save_kwargs,
    ) -> str:

        if self.ext in ignore_exts:
            return self.path

        new_path = self._target_path(target_ext)

        with Image.open(self.path) as img:

            if rgb_only:
                img = img.convert("RGB")

            img.save(
                new_path,
                pil_format,
                **save_kwargs
            )

        self._update(new_path, target_ext)

        return self.path

    def to_jpg(self, quality: int = 95) -> str:
        return self._convert_pil(
            "jpg",
            "JPEG",
            ("jpg", "jpeg"),
            rgb_only=True,
            quality=quality
        )

    def to_jpeg(self, quality: int = 95) -> str:
        return self.to_jpg(quality)

    def to_png(self) -> str:
        return self._convert_pil(
            "png",
            "PNG",
            ("png",),
            optimize=True
        )

    def to_gif(self) -> str:
        return self._convert_pil(
            "gif",
            "GIF",
            ("gif",)
        )

    def to_bmp(self) -> str:
        return self._convert_pil(
            "bmp",
            "BMP",
            ("bmp",),
            rgb_only=True
        )

    def to_webp(self, quality: int = 95) -> str:
        return self._convert_pil(
            "webp",
            "WEBP",
            ("webp",),
            quality=quality
        )

    def to_tiff(self) -> str:
        return self._convert_pil(
            "tiff",
            "TIFF",
            ("tiff", "tif")
        )

    def to_tif(self) -> str:
        return self.to_tiff()

    def to_ico(
        self,
        sizes: list[tuple[int, int]] | None = None,
    ) -> str:

        if sizes is None:
            sizes = [(64, 64)]

        return self._convert_pil(
            "ico",
            "ICO",
            ("ico",),
            sizes=sizes
        )

    def to_heic(self, quality: int = 90) -> str:
        return self._convert_pil(
            "heic",
            "HEIF",
            ("heic", "heif"),
            quality=quality
        )

    def to_heif(self, quality: int = 90) -> str:
        return self.to_heic(quality)

    def to_avif(self, quality: int = 90) -> str:
        return self._convert_pil(
            "avif",
            "AVIF",
            ("avif",),
            quality=quality
        )

    # ==========================================
    # FFMPEG — КОНВЕРТАЦИЯ АУДИО И ВИДЕО
    # ==========================================

    def _convert_ffmpeg(
        self,
        target_ext: str,
        ignore_exts: tuple,
        extra_args: list[str] | None = None,
    ) -> str:

        if self.ext in ignore_exts:
            return self.path

        ffmpeg = self._check_ffmpeg()

        new_path = self._target_path(target_ext)

        cmd = [
            ffmpeg,
            "-y",
            "-i",
            self.path
        ]

        if extra_args:
            cmd += extra_args

        cmd.append(str(new_path))

        subprocess.run(
            cmd,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        if not new_path.exists():
            raise RuntimeError(
                f"FFmpeg не создал файл: {new_path}"
            )

        self._update(new_path, target_ext)

        return self.path

    # ==========================================
    # VIDEO
    # ==========================================

    def to_mp4(self) -> str:
        return self._convert_ffmpeg(
            "mp4",
            ("mp4",),
            ["-c:v", "libx264", "-c:a", "aac"]
        )

    def to_mkv(self) -> str:
        return self._convert_ffmpeg(
            "mkv",
            ("mkv",),
            ["-c", "copy"]
        )

    def to_avi(self) -> str:
        return self._convert_ffmpeg("avi", ("avi",))

    def to_mov(self) -> str:
        return self._convert_ffmpeg(
            "mov",
            ("mov",),
            ["-c", "copy"]
        )

    def to_wmv(self) -> str:
        return self._convert_ffmpeg("wmv", ("wmv",))

    def to_flv(self) -> str:
        return self._convert_ffmpeg("flv", ("flv",))

    def to_webm(self) -> str:
        return self._convert_ffmpeg(
            "webm",
            ("webm",),
            ["-c:v", "libvpx-vp9", "-c:a", "libopus"]
        )

    def to_m4v(self) -> str:
        return self._convert_ffmpeg("m4v", ("m4v",))

    def to_mpg(self) -> str:
        return self._convert_ffmpeg(
            "mpg",
            ("mpg", "mpeg")
        )

    def to_mpeg(self) -> str:
        return self.to_mpg()

    def to_3gp(self) -> str:
        return self._convert_ffmpeg("3gp", ("3gp",))

    def to_3g2(self) -> str:
        return self._convert_ffmpeg("3g2", ("3g2",))

    def to_ts(self) -> str:
        return self._convert_ffmpeg("ts", ("ts",))

    def to_mts(self) -> str:
        return self._convert_ffmpeg("mts", ("mts",))

    def to_m2ts(self) -> str:
        return self._convert_ffmpeg("m2ts", ("m2ts",))

    def to_vob(self) -> str:
        return self._convert_ffmpeg("vob", ("vob",))

    def to_ogv(self) -> str:
        return self._convert_ffmpeg("ogv", ("ogv",))

    def to_rm(self) -> str:
        return self._convert_ffmpeg("rm", ("rm",))

    def to_rmvb(self) -> str:
        return self._convert_ffmpeg("rmvb", ("rmvb",))

    def to_asf(self) -> str:
        return self._convert_ffmpeg("asf", ("asf",))

    def to_divx(self) -> str:
        return self._convert_ffmpeg("divx", ("divx",))

    def to_f4v(self) -> str:
        return self._convert_ffmpeg("f4v", ("f4v",))

    # ==========================================
    # AUDIO
    # ==========================================

    def to_mp3(self, bitrate: str = "192k") -> str:
        return self._convert_ffmpeg(
            "mp3",
            ("mp3",),
            ["-b:a", bitrate]
        )

    def to_wav(self) -> str:
        return self._convert_ffmpeg("wav", ("wav",))

    def to_flac(self) -> str:
        return self._convert_ffmpeg("flac", ("flac",))

    def to_aac(self) -> str:
        return self._convert_ffmpeg("aac", ("aac",))

    def to_ogg(self) -> str:
        return self._convert_ffmpeg(
            "ogg",
            ("ogg", "oga"),
            ["-c:a", "libvorbis"]
        )

    def to_oga(self) -> str:
        return self.to_ogg()

    def to_wma(self) -> str:
        return self._convert_ffmpeg("wma", ("wma",))

    def to_m4a(self) -> str:
        return self._convert_ffmpeg("m4a", ("m4a",))

    def to_opus(self) -> str:
        return self._convert_ffmpeg(
            "opus",
            ("opus",),
            ["-c:a", "libopus"]
        )

    def to_aiff(self) -> str:
        return self._convert_ffmpeg(
            "aiff",
            ("aiff", "aif")
        )

    def to_aif(self) -> str:
        return self.to_aiff()

    def to_alac(self) -> str:
        return self._convert_ffmpeg(
            "alac",
            ("alac",),
            ["-c:a", "alac"]
        )

    def to_ape(self) -> str:
        return self._convert_ffmpeg("ape", ("ape",))

    def to_mid(self) -> str:
        return self._convert_ffmpeg("mid", ("mid", "midi"))

    def to_midi(self) -> str:
        return self.to_mid()

    def to_amr(self) -> str:
        return self._convert_ffmpeg("amr", ("amr",))

    # ==========================================
    # UNIVERSAL CONVERSION
    # ==========================================

    def convert_to(self, target_ext: str) -> str:

        target_ext = target_ext.lower().lstrip(".")

        self._validate_ext(target_ext)

        method = getattr(
            self,
            f"to_{target_ext}",
            None
        )

        if method is None:
            raise NotImplementedError(
                f"Конвертация в .{target_ext} не реализована"
            )

        return method()
