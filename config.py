import os
from pathlib import Path

BASE_DIR = Path(__file__).parent

# Default install locations from winget (adjust if yours differ, or set the environment variables)
WINGET = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
_FFMPEG_BIN = WINGET / "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe" / "ffmpeg-9.0.1-full_build" / "bin"
FFMPEG_EXE = os.environ.get("ESTELA_FFMPEG", str(_FFMPEG_BIN / "ffmpeg.exe"))
FFPROBE_EXE = os.environ.get("ESTELA_FFPROBE", str(_FFMPEG_BIN / "ffprobe.exe"))
POPPLER_BIN_DIR = os.environ.get("ESTELA_POPPLER", str(WINGET / "oschwartz10612.Poppler_Microsoft.Winget.Source_8wekyb3d8bbwe" / "poppler-25.07.0" / "Library" / "bin"))
TESSERACT_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
TESSDATA_DIR = str(BASE_DIR / "tessdata")
PIPER_VOICES_DIR = BASE_DIR / "piper_voices"

PORT = 5000
