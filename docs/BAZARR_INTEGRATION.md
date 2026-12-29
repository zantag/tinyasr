# Bazarr Integration Guide

This guide explains how to integrate TinyASR WebService with Bazarr for automatic subtitle generation.

## Overview

Bazarr is a companion application to Sonarr and Radarr that manages and downloads subtitles based on your requirements. With TinyASR WebService, Bazarr can generate subtitles automatically from video audio when subtitles are not available.

## Prerequisites

- Running TinyASR WebService instance
- Bazarr installed (Docker or native)
- Video files with audio tracks

## Setup Instructions

### Method 1: Docker Compose (Recommended)

Create a `docker-compose.yml` with both services:

```yaml
version: '3.8'

services:
  tinyasr-webservice:
    build: ./tinyasr-webservice
    container_name: tinyasr-webservice
    restart: unless-stopped
    ports:
      - "9000:9000"
    environment:
      - LOG_LEVEL=INFO
      - DEFAULT_LANGUAGE=en
      - MAX_AUDIO_DURATION=600
    volumes:
      - ./tinyasr-models:/app/models

  bazarr:
    image: lscr.io/linuxserver/bazarr:latest
    container_name: bazarr
    restart: unless-stopped
    environment:
      - PUID=1000
      - PGID=1000
      - TZ=Europe/Sofia
    volumes:
      - ./bazarr-config:/config
      - ./media:/media
    ports:
      - "6767:6767"
    depends_on:
      - tinyasr-webservice

networks:
  default:
    name: media-services
```

Start services:
```bash
docker-compose up -d
```

### Method 2: Separate Installations

If running services separately, ensure they can communicate:

**TinyASR WebService:**
```bash
# Start on port 9000
docker run -d -p 9000:9000 tinyasr-webservice
```

**Bazarr:**
- If Docker: use `--network host` or link containers
- If native: TinyASR should be accessible at `http://localhost:9000`

## Bazarr Configuration

### Step 1: Access Bazarr Settings

1. Open Bazarr web interface: `http://localhost:6767`
2. Go to **Settings** → **Subtitles**
3. Find **Speech Recognition** section

### Step 2: Configure ASR Provider

Depending on your Bazarr version, configuration may vary:

#### Option A: Whisper Provider (if available)

1. **Provider**: Select `Whisper` or `OpenAI Whisper`
2. **API Base URL**: `http://tinyasr-webservice:9000/v1`
   - If Docker Compose: use service name `tinyasr-webservice`
   - If separate: use `http://localhost:9000/v1` or server IP
3. **Model**: `whisper-1` (this is ignored by TinyASR but required by OpenAI API format)
4. **API Key**: Leave empty or enter any value (not used by TinyASR)

#### Option B: Custom ASR Provider

If Bazarr supports custom ASR providers:

1. **Provider Type**: `Custom` or `OpenAI-Compatible`
2. **Endpoint URL**: `http://tinyasr-webservice:9000/v1/audio/transcriptions`
3. **Request Format**: `multipart/form-data`
4. **Model Parameter**: `whisper-1`

### Step 3: Language Settings

**Auto-detect Language:**
- Enable **Auto-detect language** in Bazarr
- TinyASR will use TinyLID for automatic detection

**Or specify default language:**
- Set **Default Language**: `en` (or your preferred language)
- TinyASR will use this language when detection is disabled

### Step 4: Format Settings

**Subtitle Format:**
- **Output Format**: `SRT` (recommended) or `VTT`
- TinyASR supports both formats

**Quality Settings:**
- **Maximum Audio Duration**: 600 seconds (10 minutes)
  - Longer files may time out
  - Adjust `MAX_AUDIO_DURATION` in TinyASR if needed

### Step 5: Enable Speech Recognition

1. Enable **Use Speech Recognition** checkbox
2. Configure **When to use**:
   - `When no subtitles found` (recommended)
   - `Always generate subtitles`
   - `As fallback only`

3. Set **Languages**:
   - Select languages you want to generate
   - Ensure they're in TinyASR's `SUPPORTED_LANGUAGES`

4. **Save Settings**

## Testing Integration

### Test 1: Health Check

```bash
# From Bazarr container or host
curl http://tinyasr-webservice:9000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "supported_languages": ["en", "de", "fr", "es", "ru", "bg", "ja", "zh"]
}
```

### Test 2: Manual Transcription

```bash
# Test transcription with sample audio
curl -X POST http://tinyasr-webservice:9000/v1/audio/transcriptions \
  -F "file=@test-audio.mp3" \
  -F "model=whisper-1" \
  -F "response_format=srt" \
  -F "language=en"
```

### Test 3: Bazarr Workflow

1. Add a video file to Bazarr's monitored library
2. In Bazarr, manually trigger subtitle search for that video
3. Select "Generate with Speech Recognition"
4. Monitor Bazarr logs for transcription progress
5. Verify generated subtitle file appears

## Monitoring and Logs

### TinyASR Logs

```bash
# Docker
docker-compose logs -f tinyasr-webservice

# Check for transcription requests
docker-compose logs tinyasr-webservice | grep "Transcribing"
```

### Bazarr Logs

```bash
# Docker
docker-compose logs -f bazarr

# Check for ASR activity
docker-compose logs bazarr | grep -i "speech\|whisper\|transcri"
```

### Bazarr Log Location (Native)

- Linux: `/opt/bazarr/data/logs/bazarr.log`
- Windows: `C:\ProgramData\Bazarr\logs\bazarr.log`

Look for entries like:
```
INFO - Generating subtitles using speech recognition
INFO - Sending request to http://tinyasr-webservice:9000/v1/audio/transcriptions
INFO - Subtitle generated successfully for <video_name>
```

## Troubleshooting

### Issue: "Connection refused"

**Symptoms:** Bazarr can't reach TinyASR

**Solutions:**
1. Verify TinyASR is running: `docker ps | grep tinyasr`
2. Check Docker network: `docker network inspect media-services`
3. Test connectivity from Bazarr container:
   ```bash
   docker exec bazarr curl http://tinyasr-webservice:9000/health
   ```
4. If separate hosts, use correct IP: `http://192.168.1.100:9000/v1`

### Issue: "Transcription timeout"

**Symptoms:** Long videos fail to generate subtitles

**Solutions:**
1. Increase `MAX_AUDIO_DURATION` in TinyASR
2. Increase timeout in Bazarr settings
3. Split long videos into shorter segments

### Issue: "Language not supported"

**Symptoms:** Error about unsupported language

**Solutions:**
1. Check TinyASR `SUPPORTED_LANGUAGES`: 
   ```bash
   curl http://localhost:9000/health
   ```
2. Update Bazarr to use supported language
3. Enable auto-detect in Bazarr

### Issue: "Poor subtitle quality"

**Symptoms:** Incorrect or incomplete transcriptions

**Solutions:**
1. Check audio quality (clear speech, low background noise)
2. Verify correct language is detected/specified
3. Check TinyASR logs for detection confidence
4. Consider audio preprocessing (noise reduction)

### Issue: "High CPU/Memory usage"

**Symptoms:** Slow performance or crashes

**Solutions:**
1. Limit concurrent transcriptions in Bazarr
2. Adjust `MAX_WORKERS` in TinyASR
3. Set `MODEL_IDLE_TIMEOUT` to unload models
4. Increase Docker resource limits

## Performance Tips

### For Large Libraries

1. **Prioritize files**: Configure Bazarr to prioritize recent or specific shows
2. **Schedule off-peak**: Run subtitle generation during low-usage hours
3. **Batch processing**: Enable queue management in Bazarr

### Resource Optimization

```yaml
# docker-compose.yml - limit resources
services:
  tinyasr-webservice:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

### Network Optimization

If TinyASR is on a different host:
```yaml
# Use hostname instead of IP for reliability
API_BASE_URL: http://tinyasr-server.local:9000/v1
```

## Advanced Configuration

### Multiple Language Profiles

Create different Bazarr profiles for different languages:

**Profile 1: English Content**
- Language: English
- TinyASR endpoint: `http://tinyasr:9000/v1`
- Force language: `en`

**Profile 2: Multi-language Content**
- Language: Multiple
- TinyASR endpoint: `http://tinyasr:9000/v1`
- Auto-detect: Enabled

### Custom Post-Processing

Add script in Bazarr to refine TinyASR output:

```python
# /config/custom_pp.py
import sys

subtitle_file = sys.argv[1]

# Read subtitle
with open(subtitle_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Custom processing (e.g., fix known issues)
content = content.replace('[Music]', '♪')

# Write back
with open(subtitle_file, 'w', encoding='utf-8') as f:
    f.write(content)
```

Configure in Bazarr: **Settings** → **Subtitles** → **Custom Post-Processing**

## Example Workflow

**Complete setup for a Sonarr/Radarr/Bazarr stack:**

```yaml
version: '3.8'

services:
  # ASR Service
  tinyasr:
    build: ./tinyasr-webservice
    container_name: tinyasr
    restart: unless-stopped
    environment:
      - LOG_LEVEL=WARNING
      - DEFAULT_LANGUAGE=en
    volumes:
      - tinyasr-models:/app/models
    networks:
      - media

  # Subtitle Management
  bazarr:
    image: lscr.io/linuxserver/bazarr:latest
    container_name: bazarr
    environment:
      - PUID=1000
      - PGID=1000
    volumes:
      - bazarr-config:/config
      - media:/media
    ports:
      - "6767:6767"
    depends_on:
      - tinyasr
    networks:
      - media

  # TV Show Management
  sonarr:
    image: lscr.io/linuxserver/sonarr:latest
    container_name: sonarr
    volumes:
      - sonarr-config:/config
      - media:/media
    ports:
      - "8989:8989"
    networks:
      - media

  # Movie Management
  radarr:
    image: lscr.io/linuxserver/radarr:latest
    container_name: radarr
    volumes:
      - radarr-config:/config
      - media:/media
    ports:
      - "7878:7878"
    networks:
      - media

volumes:
  tinyasr-models:
  bazarr-config:
  sonarr-config:
  radarr-config:
  media:

networks:
  media:
    name: media-network
```

## Support

For integration issues:
- TinyASR: https://github.com/yourusername/tinyasr-webservice/issues
- Bazarr: https://github.com/morpheus65535/bazarr/issues
