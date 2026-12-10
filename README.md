# Estela

Convierte PDFs en audiolibros en español (`.m4b` con capítulos reales), pensado para escuchar en iPhone vía Books o BookPlayer. App nativa de Windows, sin nube de por medio salvo por el motor de voz que elijas.

## Cómo funciona

1. Extrae el texto del PDF (con OCR automático vía Tesseract para páginas escaneadas, con filtro de calidad para descartar ruido/imágenes).
2. Detecta capítulos usando el índice real del PDF si existe, o encabezados por patrón como respaldo.
3. Sintetiza voz por fragmentos, con dos motores a elegir:
   - **edge-tts** — voces neuronales gratis de Microsoft, en la nube, buena calidad.
   - **Piper** — 100% local/offline, sin depender de ningún servidor externo.
4. Arma el `.m4b` final con `ffmpeg`, con marcadores de capítulo reales.
5. Interfaz web local (Flask) con selector de voz, preview, progreso en vivo y descarga — accesible desde cualquier dispositivo en la misma red WiFi.

## Requisitos

- Windows con Python 3.
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/) (via `winget install Gyan.FFmpeg`)
- [Tesseract-OCR](https://github.com/UB-Mannheim/tesseract) + paquete de idioma español (via `winget install UB-Mannheim.TesseractOCR`)
- [Poppler](https://github.com/oschwartz10612/poppler-windows) (via `winget install oschwartz10612.Poppler`)

Ajusta las rutas de esos binarios en `config.py` según donde queden instalados en tu máquina.

## Setup

```powershell
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
```

### Datos que no vienen en el repo (por tamaño)

- **`tessdata/spa.traineddata`** — paquete de español para OCR: <https://github.com/tesseract-ocr/tessdata/raw/main/spa.traineddata>
- **`piper_voices/*.onnx` + `*.onnx.json`** — modelos de voz de Piper, descargados de <https://huggingface.co/rhasspy/piper-voices>. Voces usadas por defecto: `es_MX-claude-high`, `es_AR-daniela-high`, `es_ES-davefx-medium`.

## Uso

Doble clic en `Estela.vbs` (o `python app.py`) — arranca el servidor en segundo plano y abre la app en Edge. Desde la interfaz hay un botón para apagar el servidor cuando termines.
