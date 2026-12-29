# Build and Test Guide

This guide explains how to build and test the TinyASR WebService in a Linux environment.

## Prerequisites

- Linux system (Ubuntu 20.04+ recommended) or WSL2
- Docker and Docker Compose
- Internet connection for downloading models
- At least 4 GB RAM
- 3 GB disk space

## Quick Start (Linux/WSL2)

### 1. Clone Repository

```bash
git clone --recursive https://github.com/yourusername/tinyasr-webservice.git
cd tinyasr-webservice
```

### 2. Build Docker Image

This will compile TinyASR from source:

```bash
# Build the image (may take 10-15 minutes)
docker-compose build

# Or build manually
docker build -t tinyasr-webservice -f docker/Dockerfile .
```

**Build process:**
1. Compiles TinyASR Rust library with C API
2. Installs Python dependencies
3. Sets up FFmpeg for audio processing
4. Copies application code

### 3. Download Models

**Option A: Automatic (inside container)**

The Dockerfile includes a placeholder for model download. Uncomment this line in `docker/Dockerfile`:

```dockerfile
# Download models (placeholder script - will be replaced with actual download)
RUN python /app/scripts/download_models.py
```

**Option B: Manual download**

```bash
# Create models directory
mkdir -p models

# Download tinylid (language detection model)
wget -P models https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/tinylid.bin

# Download Silero VAD
wget -P models https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/silero_vad.onnx

# Download language models (compressed)
# Note: These are example URLs - check HuggingFace for actual paths
wget -P models https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/multilang/en.tzf.gz
wget -P models https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/multilang/de.tzf.gz
# ... (repeat for other languages)

# Decompress models
cd models
gunzip *.gz
cd ..
```

### 4. Start Service

```bash
# Start with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs -f

# Wait for "Application startup complete" message
```

### 5. Test API

```bash
# Health check
curl http://localhost:9000/health

# Expected response:
# {"status":"healthy","version":"0.1.0","supported_languages":["en","de","fr","es","ru","bg","ja","zh"]}

# Test with sample audio (create a short audio file or use existing)
curl -X POST http://localhost:9000/v1/audio/transcriptions \
  -F "file=@test-audio.mp3" \
  -F "model=whisper-1" \
  -F "response_format=json"
```

## Development Build (Local)

### Prerequisites

- Python 3.10+
- Rust toolchain (rustc, cargo)
- FFmpeg development libraries
- Build tools (gcc, make)

### Setup

```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt update
sudo apt install -y \
    build-essential \
    pkg-config \
    libavcodec-dev \
    libavformat-dev \
    libavutil-dev \
    libswresample-dev \
    ffmpeg \
    curl

# Install Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source $HOME/.cargo/env

# Build TinyASR library
cd external/tinyasr
cargo build --release --features c-api
cd ../..

# Install library system-wide
sudo cp external/tinyasr/target/release/libtinyasr.so /usr/local/lib/
sudo cp -r external/tinyasr/include/* /usr/local/include/tinyasr/
sudo ldconfig

# Install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt

# Download models
mkdir -p models
python scripts/download_models.py

# Run tests
pytest tests/ -v

# Start development server
python -m app.main
```

## Testing

### Unit Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_audio_processor.py -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### Integration Test with Sample Audio

Create test audio file:

```bash
# Generate 5-second sine wave (requires ffmpeg)
ffmpeg -f lavfi -i "sine=frequency=1000:duration=5" -ac 1 -ar 16000 test-audio.wav

# Or download sample
wget https://www2.cs.uic.edu/~i101/SoundFiles/preamble10.wav -O test-audio.wav
```

Test transcription:

```bash
# JSON response
curl -X POST http://localhost:9000/v1/audio/transcriptions \
  -F "file=@test-audio.wav" \
  -F "model=whisper-1" \
  -F "response_format=json" \
  | jq .

# SRT subtitles
curl -X POST http://localhost:9000/v1/audio/transcriptions \
  -F "file=@test-audio.wav" \
  -F "model=whisper-1" \
  -F "response_format=srt"

# VTT subtitles
curl -X POST http://localhost:9000/v1/audio/transcriptions \
  -F "file=@test-audio.wav" \
  -F "model=whisper-1" \
  -F "response_format=vtt"
```

### Load Testing

```bash
# Install Apache Bench
sudo apt install apache2-utils

# Simple load test (requires multipart file)
# Note: This is a simplified example
ab -n 10 -c 2 http://localhost:9000/health
```

## Bazarr Integration Testing

### Setup Bazarr

```bash
# Start Bazarr alongside TinyASR
docker-compose -f docker-compose-with-bazarr.yml up -d
```

Where `docker-compose-with-bazarr.yml`:

```yaml
version: '3.8'

services:
  tinyasr-webservice:
    build: .
    ports:
      - "9000:9000"
    networks:
      - media

  bazarr:
    image: lscr.io/linuxserver/bazarr:latest
    environment:
      - PUID=1000
      - PGID=1000
      - TZ=UTC
    volumes:
      - ./test-bazarr/config:/config
      - ./test-media:/media
    ports:
      - "6767:6767"
    depends_on:
      - tinyasr-webservice
    networks:
      - media

networks:
  media:
```

### Configure Bazarr

1. Open http://localhost:6767
2. Complete initial setup
3. Go to Settings → Subtitles → Speech Recognition
4. Configure:
   - API Base URL: `http://tinyasr-webservice:9000/v1`
   - Model: `whisper-1`
   - Enable: Yes

### Test Workflow

```bash
# Create test video directory
mkdir -p test-media/movies

# Add sample video (with audio, no subtitles)
cp your-test-video.mp4 test-media/movies/

# In Bazarr UI:
# 1. Add movie to library
# 2. Search for subtitles
# 3. Select "Generate with Speech Recognition"
# 4. Monitor logs

# Check TinyASR logs
docker-compose logs -f tinyasr-webservice | grep "Transcribing"

# Check Bazarr logs
docker-compose logs -f bazarr | grep -i "speech"
```

## Troubleshooting

### Build Errors

**Rust compilation fails:**
```bash
# Update Rust
rustup update

# Clean and rebuild
cd external/tinyasr
cargo clean
cargo build --release --features c-api
```

**Python dependency errors:**
```bash
# Upgrade pip
pip install --upgrade pip

# Install with verbose output
pip install -r requirements.txt -v
```

### Runtime Errors

**Library not found:**
```bash
# Check library exists
ls -lh /usr/local/lib/libtinyasr.so

# Update library cache
sudo ldconfig

# Check dependencies
ldd /usr/local/lib/libtinyasr.so
```

**Models not found:**
```bash
# Check models directory
ls -lh models/

# Re-download if needed
python scripts/download_models.py
```

**Audio processing errors:**
```bash
# Check FFmpeg
ffmpeg -version

# Test audio file
ffprobe test-audio.mp3
```

### Performance Issues

**Slow transcription:**
```bash
# Check CPU usage
docker stats tinyasr-webservice

# Increase workers
docker-compose stop
# Edit docker-compose.yml: MAX_WORKERS=8
docker-compose up -d
```

**High memory usage:**
```bash
# Enable model unloading
# Edit docker-compose.yml: MODEL_IDLE_TIMEOUT=180
docker-compose restart
```

## CI/CD Pipeline Example

`.github/workflows/build-and-test.yml`:

```yaml
name: Build and Test

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
      with:
        submodules: recursive
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements-dev.txt
    
    - name: Run tests
      run: |
        pytest tests/ -v --cov=app
    
    - name: Build Docker image
      run: |
        docker build -t tinyasr-webservice .
    
    - name: Test Docker image
      run: |
        docker run -d -p 9000:9000 --name test-container tinyasr-webservice
        sleep 10
        curl -f http://localhost:9000/health || exit 1
        docker stop test-container
```

## Next Steps

After successful build and test:

1. **Production Deployment**: Follow [DEPLOYMENT.md](docs/DEPLOYMENT.md)
2. **Bazarr Integration**: Follow [BAZARR_INTEGRATION.md](docs/BAZARR_INTEGRATION.md)
3. **Monitoring Setup**: Configure logging and metrics
4. **Backup Strategy**: Set up model and config backups

## Support

For build issues:
- Check [GitHub Issues](https://github.com/yourusername/tinyasr-webservice/issues)
- Review [TinyASR documentation](https://github.com/dkaraush/tinyasr)
- Contact maintainers
