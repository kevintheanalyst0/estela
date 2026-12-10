import os
import shutil
import threading
import uuid
from pathlib import Path

from flask import Flask, render_template, request, jsonify, send_file, abort

import converter
import config
from voices import VOICES_BY_COUNTRY, DEFAULT_VOICE, ALL_VOICE_IDS

BASE_DIR = Path(__file__).parent
JOBS_DIR = BASE_DIR / "jobs"
OUTPUT_DIR = BASE_DIR / "output"
PREVIEW_DIR = BASE_DIR / "previews"
for d in (JOBS_DIR, OUTPUT_DIR, PREVIEW_DIR):
    d.mkdir(exist_ok=True)

PREVIEW_TEXT = "Hola, así vas a escuchar tu audiolibro. Espero que suene bien, loco."
ACTIVE_STATES = {"en_cola", "extrayendo", "limpiando", "capitulos", "narrando", "empaquetando"}

app = Flask(__name__)
JOBS: dict[str, dict] = {}


def _cancelled(job: dict, work_dir: Path) -> bool:
    if not job.get("cancel_requested"):
        return False
    job["state"] = "cancelado"
    job["message"] = "Conversión cancelada."
    job["percent"] = 0
    shutil.rmtree(work_dir, ignore_errors=True)
    return True


def run_conversion(job_id: str, pdf_path: Path, voice: str, book_title: str):
    job = JOBS[job_id]
    work_dir = JOBS_DIR / job_id
    try:
        job["state"] = "extrayendo"
        pages_text = converter.extract_page_texts(
            str(pdf_path),
            progress_cb=lambda done, total: job.update(
                {"message": f"Extrayendo texto: página {done}/{total}"}
            ),
        )
        if _cancelled(job, work_dir):
            return

        job["state"] = "limpiando"
        job["message"] = "Limpiando texto..."
        pages_text = converter.clean_pages(pages_text)

        job["state"] = "capitulos"
        job["message"] = "Detectando capítulos..."
        chapters = converter.build_chapters(str(pdf_path), pages_text, book_title)
        if not chapters:
            job["state"] = "error"
            job["message"] = "No se pudo extraer texto legible de este PDF."
            return
        if _cancelled(job, work_dir):
            return

        total_chunks = sum(len(converter.chunk_text(c["text"])) for c in chapters)
        done_chunks = 0

        ext = converter.chunk_extension(voice)
        job["state"] = "narrando"
        chapter_audio_files = []
        chapter_titles = []
        for ci, chapter in enumerate(chapters):
            chunks = converter.chunk_text(chapter["text"])
            chunk_files = []
            for si, chunk in enumerate(chunks):
                if _cancelled(job, work_dir):
                    return
                out_path = work_dir / f"ch{ci:03d}_chunk{si:04d}.{ext}"
                converter.synthesize_chunk_sync(chunk, voice, out_path)
                chunk_files.append(out_path)
                done_chunks += 1
                job["percent"] = int(done_chunks / max(total_chunks, 1) * 90)
                job["message"] = f"Narrando capítulo {ci + 1}/{len(chapters)} ({done_chunks}/{total_chunks} fragmentos)"

            if _cancelled(job, work_dir):
                return
            chapter_out = work_dir / f"chapter_{ci:03d}.{ext}"
            converter.concat_audio_files(chunk_files, chapter_out, work_dir)
            for cf in chunk_files:
                cf.unlink(missing_ok=True)
            chapter_audio_files.append(chapter_out)
            chapter_titles.append(chapter["title"])

        job["state"] = "empaquetando"
        job["message"] = "Armando el archivo .m4b con capítulos..."
        job["percent"] = 95
        output_path = OUTPUT_DIR / f"{job_id}.m4b"
        converter.build_m4b(chapter_audio_files, chapter_titles, book_title, work_dir, output_path)

        for f in chapter_audio_files:
            f.unlink(missing_ok=True)

        job["state"] = "listo"
        job["percent"] = 100
        job["message"] = "¡Listo!"
        job["download_name"] = f"{book_title}.m4b"
    except Exception as e:
        job["state"] = "error"
        job["message"] = f"Error: {e}"


@app.route("/")
def index():
    return render_template("index.html", voices_by_country=VOICES_BY_COUNTRY, default_voice=DEFAULT_VOICE)


@app.route("/manifest.json")
def manifest():
    return send_file(BASE_DIR / "manifest.json", mimetype="application/manifest+json")


@app.route("/sw.js")
def service_worker():
    return send_file(BASE_DIR / "sw.js", mimetype="application/javascript")


@app.route("/static/<path:filename>")
def static_files(filename):
    return send_file(BASE_DIR / "static" / filename)


@app.route("/preview")
def preview():
    voice = request.args.get("voice", DEFAULT_VOICE)
    if voice not in ALL_VOICE_IDS:
        abort(400)
    ext = converter.chunk_extension(voice)
    safe_name = voice.replace(":", "_")
    out_path = PREVIEW_DIR / f"{safe_name}.{ext}"
    if not out_path.exists():
        converter.synthesize_chunk_sync(PREVIEW_TEXT, voice, out_path)
    mimetype = "audio/wav" if ext == "wav" else "audio/mpeg"
    return send_file(out_path, mimetype=mimetype)


@app.route("/convert", methods=["POST"])
def convert():
    uploaded = request.files.get("pdf")
    voice = request.form.get("voice", DEFAULT_VOICE)
    title = request.form.get("title", "").strip()

    if not uploaded or uploaded.filename == "":
        return jsonify({"error": "No se subió ningún PDF."}), 400
    if voice not in ALL_VOICE_IDS:
        return jsonify({"error": "Voz inválida."}), 400

    job_id = uuid.uuid4().hex[:12]
    work_dir = JOBS_DIR / job_id
    work_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = work_dir / "input.pdf"
    uploaded.save(pdf_path)

    book_title = title or Path(uploaded.filename).stem

    JOBS[job_id] = {"state": "en_cola", "message": "En cola...", "percent": 0}
    thread = threading.Thread(
        target=run_conversion, args=(job_id, pdf_path, voice, book_title), daemon=True
    )
    thread.start()

    return jsonify({"job_id": job_id})


@app.route("/status/<job_id>")
def status(job_id):
    job = JOBS.get(job_id)
    if not job:
        return jsonify({"error": "Trabajo no encontrado"}), 404
    return jsonify(job)


@app.route("/download/<job_id>")
def download(job_id):
    job = JOBS.get(job_id)
    if not job or job.get("state") != "listo":
        abort(404)
    output_path = OUTPUT_DIR / f"{job_id}.m4b"
    if not output_path.exists():
        abort(404)
    return send_file(output_path, as_attachment=True, download_name=job.get("download_name", "audiolibro.m4b"))


@app.route("/cancel/<job_id>", methods=["POST"])
def cancel(job_id):
    job = JOBS.get(job_id)
    if not job:
        return jsonify({"error": "Trabajo no encontrado"}), 404
    if job.get("state") not in ACTIVE_STATES:
        return jsonify({"error": "Esta conversión ya no está activa."}), 409
    job["cancel_requested"] = True
    return jsonify({"ok": True})


@app.route("/shutdown", methods=["POST"])
def shutdown():
    active = [j for j in JOBS.values() if j.get("state") in ACTIVE_STATES]
    if active:
        return jsonify({"error": "Hay una conversión en curso, espera a que termine."}), 409
    threading.Timer(0.5, lambda: os._exit(0)).start()
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=False)
