import asyncio
import re
import subprocess
import wave
from pathlib import Path

import edge_tts
import pytesseract
from pdf2image import convert_from_path
from piper import PiperVoice
from pypdf import PdfReader

import config

_piper_cache: dict[str, PiperVoice] = {}

pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_EXE
TESSERACT_CONFIG = f'--tessdata-dir "{config.TESSDATA_DIR}"'

MAX_CHUNK_CHARS = 1800
MIN_PAGE_TEXT_CHARS = 15
OCR_MIN_WORDS = 8
OCR_MIN_ALPHA_RATIO = 0.55

CHAPTER_PATTERNS = [
    re.compile(r"^\s*(cap[ií]tulo)\s+([0-9]+|[ivxlcdm]+)\b", re.IGNORECASE),
    re.compile(r"^\s*(parte)\s+([0-9]+|[ivxlcdm]+)\b", re.IGNORECASE),
    re.compile(r"^\s*(pr[oó]logo|epílogo|epilogo|introducci[oó]n)\s*$", re.IGNORECASE),
]

NO_WINDOW = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0


def _alpha_ratio(text: str) -> float:
    if not text:
        return 0.0
    letters = sum(1 for c in text if c.isalpha())
    return letters / max(len(text), 1)


def extract_page_texts(pdf_path: str, progress_cb=None) -> list[str]:
    reader = PdfReader(pdf_path)
    pages_text = []
    total = len(reader.pages)
    for i, page in enumerate(reader.pages):
        text = (page.extract_text() or "").strip()
        if len(text) < MIN_PAGE_TEXT_CHARS:
            text = _ocr_page(pdf_path, i + 1)
        pages_text.append(text)
        if progress_cb:
            progress_cb(i + 1, total)
    return pages_text


def _ocr_page(pdf_path: str, page_number: int) -> str:
    try:
        images = convert_from_path(
            pdf_path, dpi=200, first_page=page_number, last_page=page_number,
            poppler_path=config.POPPLER_BIN_DIR,
        )
        if not images:
            return ""
        raw = pytesseract.image_to_string(images[0], lang="spa", config=TESSERACT_CONFIG)
    except Exception:
        return ""
    words = raw.split()
    if len(words) < OCR_MIN_WORDS or _alpha_ratio(raw) < OCR_MIN_ALPHA_RATIO:
        return ""
    return raw.strip()


def clean_pages(pages_text: list[str]) -> list[str]:
    line_counts: dict[str, int] = {}
    per_page_lines = []
    for text in pages_text:
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        per_page_lines.append(lines)
        for ln in lines:
            if len(ln) <= 70:
                line_counts[ln] = line_counts.get(ln, 0) + 1

    n_pages = max(len(pages_text), 1)
    noise_lines = {ln for ln, count in line_counts.items() if count / n_pages > 0.4 and n_pages > 3}

    cleaned = []
    for lines in per_page_lines:
        kept = [ln for ln in lines if ln not in noise_lines]
        joined = " ".join(kept)
        joined = re.sub(r"(\w)-\s+(\w)", r"\1\2", joined)
        joined = re.sub(r"\s+", " ", joined).strip()
        cleaned.append(joined)
    return cleaned


def find_outline_chapters(pdf_path: str) -> list[dict]:
    reader = PdfReader(pdf_path)
    try:
        outline = reader.outline
    except Exception:
        return []

    chapters = []
    for item in outline:
        if isinstance(item, list):
            continue
        try:
            page_num = reader.get_destination_page_number(item)
            title = str(item.title).strip()
        except Exception:
            continue
        if title:
            chapters.append({"title": title, "start_page": page_num})

    chapters.sort(key=lambda c: c["start_page"])
    deduped = []
    seen_pages = set()
    for c in chapters:
        if c["start_page"] not in seen_pages:
            deduped.append(c)
            seen_pages.add(c["start_page"])
    return deduped


def find_regex_chapters(pages_text: list[str]) -> list[dict]:
    chapters = []
    for i, text in enumerate(pages_text):
        first_line = text[:80]
        for pattern in CHAPTER_PATTERNS:
            m = pattern.match(first_line)
            if m:
                chapters.append({"title": m.group(0).strip().title(), "start_page": i})
                break
    return chapters


def build_chapters(pdf_path: str, pages_text: list[str], book_title: str) -> list[dict]:
    n_pages = len(pages_text)
    chapters = find_outline_chapters(pdf_path)
    if len(chapters) < 2:
        chapters = find_regex_chapters(pages_text)
    if len(chapters) < 2:
        chapters = [{"title": book_title, "start_page": 0}]

    for idx, ch in enumerate(chapters):
        ch["end_page"] = (chapters[idx + 1]["start_page"] if idx + 1 < len(chapters) else n_pages)
        ch["text"] = " ".join(pages_text[ch["start_page"]:ch["end_page"]]).strip()
    return [c for c in chapters if c["text"]]


def chunk_text(text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks, current = [], ""
    for sentence in sentences:
        if len(current) + len(sentence) + 1 > max_chars and current:
            chunks.append(current.strip())
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current.strip():
        chunks.append(current.strip())
    return chunks


async def synthesize_chunk(text: str, voice_name: str, out_path: Path):
    communicate = edge_tts.Communicate(text, voice_name)
    await communicate.save(str(out_path))


def _get_piper_voice(name: str) -> PiperVoice:
    if name not in _piper_cache:
        model_path = config.PIPER_VOICES_DIR / f"{name}.onnx"
        _piper_cache[name] = PiperVoice.load(str(model_path))
    return _piper_cache[name]


def chunk_extension(voice: str) -> str:
    engine, _ = voice.split(":", 1)
    return "wav" if engine == "piper" else "mp3"


def synthesize_chunk_sync(text: str, voice: str, out_path: Path):
    engine, name = voice.split(":", 1)
    if engine == "edge":
        asyncio.run(synthesize_chunk(text, name, out_path))
    elif engine == "piper":
        piper_voice = _get_piper_voice(name)
        with wave.open(str(out_path), "wb") as wav_file:
            piper_voice.synthesize_wav(text, wav_file)
    else:
        raise ValueError(f"Motor de voz desconocido: {engine}")


def ffprobe_duration_ms(path: Path) -> int:
    result = subprocess.run(
        [config.FFPROBE_EXE, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True, creationflags=NO_WINDOW,
    )
    return int(float(result.stdout.strip()) * 1000)


def concat_audio_files(file_paths: list[Path], out_path: Path, work_dir: Path):
    list_file = work_dir / f"{out_path.stem}_concat_list.txt"
    with open(list_file, "w") as f:
        for p in file_paths:
            escaped = str(p.resolve()).replace("\\", "/")
            f.write(f"file '{escaped}'\n")
    subprocess.run(
        [config.FFMPEG_EXE, "-y", "-f", "concat", "-safe", "0", "-i", str(list_file),
         "-c", "copy", str(out_path)],
        capture_output=True, check=True, creationflags=NO_WINDOW,
    )
    list_file.unlink(missing_ok=True)


def build_m4b(chapter_audio_files: list[Path], chapter_titles: list[str],
              book_title: str, work_dir: Path, output_path: Path):
    ext = chapter_audio_files[0].suffix
    all_audio = work_dir / f"book_full{ext}"
    concat_audio_files(chapter_audio_files, all_audio, work_dir)

    metadata_path = work_dir / "chapters.txt"
    cursor = 0
    with open(metadata_path, "w", encoding="utf-8") as f:
        f.write(";FFMETADATA1\n")
        f.write(f"title={book_title}\n")
        for audio_file, title in zip(chapter_audio_files, chapter_titles):
            dur = ffprobe_duration_ms(audio_file)
            end = cursor + dur
            f.write("[CHAPTER]\nTIMEBASE=1/1000\n")
            f.write(f"START={cursor}\nEND={end}\ntitle={title}\n")
            cursor = end

    subprocess.run(
        [config.FFMPEG_EXE, "-y", "-i", str(all_audio), "-i", str(metadata_path),
         "-map_metadata", "1", "-map", "0:a", "-c:a", "aac", "-b:a", "64k", "-ac", "1",
         str(output_path)],
        capture_output=True, check=True, creationflags=NO_WINDOW,
    )
