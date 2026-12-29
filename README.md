# TinyASR WebService

[![Docker Build](https://github.com/zantag/tinyasr/actions/workflows/docker-build.yml/badge.svg)](https://github.com/zantag/tinyasr/actions/workflows/docker-build.yml)
[![Docker Pulls](https://ghcr-badge.egpl.dev/zantag/tinyasr/size)](https://github.com/zantag/tinyasr/pkgs/container/tinyasr)
[![Docker Image](https://ghcr-badge.egpl.dev/zantag/tinyasr/latest_tag?trim=major&label=latest)](https://github.com/zantag/tinyasr/pkgs/container/tinyasr)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/zantag/tinyasr?style=social)](https://github.com/zantag/tinyasr/stargazers)

REST API web service for automatic speech recognition (ASR) using [TinyASR](https://github.com/dkaraush/tinyasr) models. Compatible with Bazarr for automatic subtitle generation.

## 🚀 Quick Start

### Docker (Recommended)

```bash
docker run -d \
  --name tinyasr \
  -p 9000:9000 \
  -v /path/to/models:/app/models \
  -e TZ=Europe/Sofia \
  ghcr.io/zantag/tinyasr:latest
```

### Docker Compose

```bash
# Download docker-compose.yml
wget https://raw.githubusercontent.com/zantag/tinyasr/main/docker-compose.yml

# Start service
docker-compose up -d
```

### Unraid

Install from **Community Applications**:
1. Search for "TinyASR WebService"
2. Click Install
3. Configure and Apply

**[Full Unraid Guide →](unraid/README.md)**

## 📖 Documentation

- **[Deployment Guide](docs/DEPLOYMENT.md)** - Production deployment
- **[Bazarr Integration](docs/BAZARR_INTEGRATION.md)** - Subtitle generation setup
- **[Build Guide](BUILD_AND_TEST.md)** - Build from source
- **[Unraid Guide](unraid/README.md)** - Unraid-specific instructions

## 🌐 API Endpoints

Interactive documentation: `http://localhost:9000/docs`

### POST `/v1/audio/transcriptions`

**Example:**

```bash
curl -X POST http://localhost:9000/v1/audio/transcriptions \
  -F "file=@audio.mp3" \
  -F "model=whisper-1" \
  -F "response_format=srt"
```

## 🎯 Features

- 🚀 **Lightweight**: Quantized INT4 models (~30-38 MiB per language)
- 🌍 **Multi-language**: 8 pre-bundled + 70 more available
- 🤖 **Auto-detect**: Automatic language detection with TinyLID
- 📝 **Smart Subtitles**: VAD + punctuation segmentation
- 🔌 **OpenAI-Compatible**: Drop-in Whisper API replacement
- 🐳 **Docker Ready**: Pull and run, no build required
- 📺 **Bazarr Integration**: Automatic subtitle generation

## 🌐 Supported Languages

**Pre-bundled** (auto-downloaded on first run):
- 🇬🇧 English (`en`) - 31.9 MiB
- 🇩🇪 German (`de`) - 30.8 MiB  
- 🇫🇷 French (`fr`) - 30.8 MiB
- 🇪🇸 Spanish (`es`) - 30.7 MiB
- 🇷🇺 Russian (`ru`) - 31.9 MiB
- 🇧🇬 Bulgarian (`bg`) - 35.1 MiB
- 🇯🇵 Japanese (`ja`) - 37.0 MiB
- 🇨🇳 Chinese (`zh`) - 35.5 MiB

**Total:** ~280 MiB models + 4 MiB TinyLID

**Available:** 70+ additional languages from [TinyASR](https://github.com/dkaraush/tinyasr)

## 📊 Performance

- **Speed**: ~65-155× realtime (CPU, 4 threads)
- **Accuracy**: 5-10% WER on major languages
- **RAM**: ~500 MB - 1 GB during processing
- **CPU**: 4+ cores recommended

## 🔧 Configuration

Environment variables:

```bash
# Server
PORT=9000
LOG_LEVEL=INFO

# Models
DEFAULT_LANGUAGE=en
SUPPORTED_LANGUAGES=en,de,fr,es,ru,bg,ja,zh

# Processing
MAX_AUDIO_DURATION=600
MAX_WORKERS=4
MODEL_IDLE_TIMEOUT=300
ENABLE_LANGUAGE_DETECTION=true
```

## 📺 Bazarr Integration

**Quick Setup:**

1. Install both TinyASR and Bazarr
2. In Bazarr: Settings → Subtitles → Speech Recognition
3. Set API URL: `http://tinyasr:9000/v1`
4. Model: `whisper-1`
5. Enable and save

**[Detailed Integration Guide →](docs/BAZARR_INTEGRATION.md)**

## 🏗️ Building from Source

Requires Linux with Rust toolchain:

```bash
git clone --recursive https://github.com/zantag/tinyasr.git
cd tinyasr
docker build -t tinyasr .
```

**[Full Build Guide →](BUILD_AND_TEST.md)**

## 📸 Screenshots

**API Documentation:**
![Swagger UI](https://via.placeholder.com/800x400?text=Swagger+UI+Screenshot)

**Bazarr Integration:**
![Bazarr](https://via.placeholder.com/800x400?text=Bazarr+Integration+Screenshot)

## 🤝 Contributing

Contributions welcome! Please open an issue or pull request.

## 📜 License

Apache License 2.0 - see [LICENSE](LICENSE)

**Models:** Apache 2.0 by Telegram Messenger  
**Trained on:** [YODAS v3](https://huggingface.co/datasets/espnet/yodas3) (CC BY 3.0)

## 🙏 Credits

- **[TinyASR](https://github.com/dkaraush/tinyasr)** by Telegram
- **[Whisper ASR WebService](https://github.com/ahmetoner/whisper-asr-webservice)** (architecture inspiration)
- **[Bazarr](https://www.bazarr.media/)**

## 💬 Support

- **Issues**: [GitHub Issues](https://github.com/zantag/tinyasr/issues)
- **Discussions**: [GitHub Discussions](https://github.com/zantag/tinyasr/discussions)
- **Unraid**: Tag `@zantag` in forums

---

**Star ⭐ this repo if you find it useful!**

OpenAI-compatible transcription endpoint.
OpenAI-compatible transcription endpoint.
- `file` (required): Audio or video file
- `model` (required): Model name (e.g., "whisper-1" - ignored, uses TinyASR)
- `language` (optional): Language code (auto-detect if not specified)
- `response_format` (optional): `json`, `text`, `srt`, `vtt`, `verbose_json` (default: `json`)

**Response Formats**:

**JSON** (default):
```json
{
  "text": "This is the transcribed text.",
  "language": "en",
  "duration": 5.2
}
```

**Verbose JSON**:
```json
{
  "text": "This is the transcribed text.",
  "language": "en",
  "duration": 5.2,
  "words": [
    {"text": "This", "start": 0.0, "end": 0.3},
    {"text": "is", "start": 0.3, "end": 0.5}
  ],
  "segments": [
    {"id": 1, "start": 0.0, "end": 1.5, "text": "This is the transcribed text."}
  ]
}
```

**SRT**:
```
1
00:00:00,000 --> 00:00:01,500
This is the transcribed text.
```

**VTT**:
```
WEBVTT

00:00:00.000 --> 00:00:01.500
This is the transcribed text.
```

**Text**:
```
This is the transcribed text.
```

## Bazarr Integration

### Configure Bazarr to use TinyASR WebService

1. In Bazarr, go to **Settings** → **Subtitles** → **Speech Recognition**

2. Set **Provider**: `Whisper` (or custom ASR provider if available)

3. Set **API Base URL**: `http://tinyasr-webservice:9000/v1` (or your host URL)

4. Set **Model**: `whisper-1`

5. Enable **Auto-detect Language** or specify default language

6. Save settings

### Docker Compose with Bazarr

```yaml
version: '3.8'

services:
  tinyasr-webservice:
    build: .
    container_name: tinyasr-webservice
    ports:
      - "9000:9000"
    restart: unless-stopped

  bazarr:
    image: lscr.io/linuxserver/bazarr:latest
    container_name: bazarr
    environment:
      - PUID=1000
      - PGID=1000
      - TZ=Europe/Sofia
    volumes:
      - ./bazarr/config:/config
      - ./media/movies:/movies
      - ./media/tv:/tv
    ports:
      - "6767:6767"
    restart: unless-stopped
    depends_on:
      - tinyasr-webservice

networks:
  default:
    name: media-network
```

Then configure Bazarr to use `http://tinyasr-webservice:9000/v1` as the ASR endpoint.

## Configuration

Environment variables (`.env` file or docker-compose):

```bash
# Server
HOST=0.0.0.0
PORT=9000
LOG_LEVEL=INFO

# Models
MODEL_PATH=/app/models
DEFAULT_LANGUAGE=en
SUPPORTED_LANGUAGES=en,de,fr,es,ru,bg,ja,zh

# Audio Processing
MAX_AUDIO_DURATION=600  # seconds
SAMPLE_RATE=16000

# Features
ENABLE_LANGUAGE_DETECTION=true
MODEL_IDLE_TIMEOUT=300  # seconds (0 = never unload)

# Performance
MAX_WORKERS=4
```

## Development

### Local Development (without Docker)

**Prerequisites:**
- Python 3.10+
- Rust toolchain (for compiling TinyASR)
- FFmpeg

**Setup:**

```bash
# Install Python dependencies
pip install -r requirements-dev.txt

# Build TinyASR library
cd external/tinyasr
cargo build --release --features c-api
cd ../..

# Copy library to system path
cp external/tinyasr/target/release/libtinyasr.so /usr/local/lib/
ldconfig

# Download models (placeholder)
python scripts/download_models.py

# Run service
python -m app.main
```

### Run Tests

```bash
pytest tests/ -v
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Container                         │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │          FastAPI Web Service (Python)                 │  │
│  │  • /v1/audio/transcriptions endpoint                  │  │
│  │  • OpenAI-compatible API                              │  │
│  └──────────────────────────────────────────────────────┘  │
│                      ↓                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Audio Processing Layer (PyAV)                        │  │
│  │  • Decode audio/video → PCM samples                   │  │
│  │  • Resample to 16kHz mono                             │  │
│  └──────────────────────────────────────────────────────┘  │
│                      ↓                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  TinyASR Manager (Python ctypes bindings)             │  │
│  │  • Language detection (TinyLID)                       │  │
│  │  • Model loading/unloading                            │  │
│  │  • Transcription orchestration                        │  │
│  └──────────────────────────────────────────────────────┘  │
│                      ↓                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  libtinyasr.so (Rust/C)                               │  │
│  │  • Core ASR engine                                    │  │
│  │  • Silero VAD                                         │  │
│  │  • Word-level timestamps                              │  │
│  └──────────────────────────────────────────────────────┘  │
│                      ↓                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Subtitle Generator                                   │  │
│  │  • VAD-based segmentation                             │  │
│  │  • Punctuation-aware grouping                         │  │
│  │  • SRT/VTT formatting                                 │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  /models/  - Pre-bundled TinyASR models                     │
│  /app/     - Python application code                        │
└─────────────────────────────────────────────────────────────┘
```

## Model Accuracy

TinyASR models provide competitive accuracy at tiny sizes. See [full benchmark](https://dkaraush.github.io/tinyasr/benchmark.html).

**Example WER (Word Error Rate) on FLEURS dataset:**
- English: 7.8% WER
- Russian: 5.1% WER
- German: 7.7% WER
- French: 8.8% WER
- Spanish: 5.7% WER

## Troubleshooting

### Service won't start

```bash
# Check logs
docker-compose logs -f

# Check if models are downloaded
docker-compose exec tinyasr-webservice ls -lh /app/models

# Verify library is loaded
docker-compose exec tinyasr-webservice ldd /usr/local/lib/libtinyasr.so
```

### High memory usage

- Adjust `MODEL_IDLE_TIMEOUT` to unload models when idle
- Reduce `SUPPORTED_LANGUAGES` to load fewer models
- Limit concurrent requests in reverse proxy

### Transcription errors

- Check audio duration (max: `MAX_AUDIO_DURATION`)
- Verify audio format is supported (use FFmpeg-compatible formats)
- Check language is in `SUPPORTED_LANGUAGES`

## License

This project is licensed under the Apache License 2.0.

TinyASR models are licensed under Apache License 2.0 by Telegram Messenger.
Models were trained primarily on [YODAS v3](https://huggingface.co/datasets/espnet/yodas3) (CC BY 3.0).

## Credits

- **TinyASR**: https://github.com/dkaraush/tinyasr by Telegram
- **Whisper ASR WebService**: https://github.com/ahmetoner/whisper-asr-webservice (architecture inspiration)
- **Bazarr**: https://www.bazarr.media/

## Contributing

Contributions are welcome! Please open an issue or pull request.

## Support

For bugs and feature requests, please open an issue on GitHub.
