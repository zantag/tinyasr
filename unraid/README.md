# TinyASR WebService - Unraid Installation Guide

## Quick Installation

### Method 1: Community Applications (Recommended)

1. Install **Community Applications** plugin if not already installed
2. Search for **"TinyASR WebService"** in Apps
3. Click **Install**
4. Configure settings (defaults work for most users)
5. Click **Apply**

### Method 2: Manual Template Installation

1. Go to **Docker** tab in Unraid
2. Scroll down and click **Add Container**
3. At the bottom, set **Template repositories** to:
   ```
   https://github.com/zantag/tinyasr/tree/main/unraid
   ```
4. Click **TinyASR WebService** from the list
5. Configure settings and click **Apply**

### Method 3: Docker Compose (using Composeman plugin)

1. Install **Composeman** plugin from Community Applications
2. Go to **Docker** → **Compose** tab
3. Create new compose stack
4. Paste contents from `docker-compose.yml`
5. Click **Compose Up**

## Configuration

### Basic Settings

| Setting | Default | Description |
|---------|---------|-------------|
| **WebUI Port** | `9000` | Port for accessing the API and documentation |
| **Models Directory** | `/mnt/user/appdata/tinyasr/models` | Where models are stored (~280 MB) |
| **Default Language** | `en` | Language to use when auto-detect is off |
| **Max Audio Duration** | `600` seconds | Maximum length of audio to process |

### Advanced Settings

| Setting | Default | Description |
|---------|---------|-------------|
| **PUID** | `99` | User ID for file permissions |
| **PGID** | `100` | Group ID for file permissions |
| **Log Level** | `INFO` | Logging verbosity (DEBUG, INFO, WARNING, ERROR) |
| **Max Workers** | `4` | CPU threads for processing |
| **Model Idle Timeout** | `300` seconds | Time before unloading unused models |
| **Enable Language Detection** | `true` | Auto-detect language from audio |

### Supported Languages

Pre-bundled models (auto-downloaded on first run):
- 🇬🇧 English (`en`)
- 🇩🇪 German (`de`)
- 🇫🇷 French (`fr`)
- 🇪🇸 Spanish (`es`)
- 🇷🇺 Russian (`ru`)
- 🇧🇬 Bulgarian (`bg`)
- 🇯🇵 Japanese (`ja`)
- 🇨🇳 Chinese Simplified (`zh`)

## Usage

### Web Interface

After installation, access the interactive API documentation:

```
http://[UNRAID-IP]:9000/docs
```

### Health Check

Verify the service is running:

```bash
curl http://[UNRAID-IP]:9000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "supported_languages": ["en", "de", "fr", "es", "ru", "bg", "ja", "zh"]
}
```

### Transcribe Audio

**Using curl:**
```bash
curl -X POST http://[UNRAID-IP]:9000/v1/audio/transcriptions \
  -F "file=@audio.mp3" \
  -F "model=whisper-1" \
  -F "response_format=srt"
```

**Using Python:**
```python
from openai import OpenAI

client = OpenAI(
    base_url="http://[UNRAID-IP]:9000/v1",
    api_key="unused"
)

with open("audio.mp3", "rb") as f:
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=f,
        response_format="srt"
    )
print(transcript)
```

## Integration with Bazarr

TinyASR works seamlessly with Bazarr for automatic subtitle generation.

### Setup Steps

1. **Install both containers** (TinyASR and Bazarr)

2. **Configure Bazarr:**
   - Go to **Settings** → **Subtitles** → **Speech Recognition**
   - Set **API Base URL**: `http://[UNRAID-IP]:9000/v1`
   - Set **Model**: `whisper-1`
   - Enable **Auto-detect Language** or set default language
   - Save settings

3. **Test integration:**
   - Add a video file to Bazarr's monitored library
   - Trigger subtitle search
   - Select "Generate with Speech Recognition"
   - Monitor logs for transcription progress

### Docker Compose with Bazarr

If using Composeman, create a stack with both services:

```yaml
version: '3.8'

services:
  tinyasr:
    image: ghcr.io/zantag/tinyasr:latest
    container_name: tinyasr
    ports:
      - "9000:9000"
    environment:
      - PUID=99
      - PGID=100
      - TZ=Europe/Sofia
    volumes:
      - /mnt/user/appdata/tinyasr/models:/app/models
    restart: unless-stopped

  bazarr:
    image: lscr.io/linuxserver/bazarr:latest
    container_name: bazarr
    environment:
      - PUID=99
      - PGID=100
      - TZ=Europe/Sofia
    volumes:
      - /mnt/user/appdata/bazarr:/config
      - /mnt/user/media/movies:/movies
      - /mnt/user/media/tv:/tv
    ports:
      - "6767:6767"
    depends_on:
      - tinyasr
    restart: unless-stopped

networks:
  default:
    name: media-network
```

Then in Bazarr, use:
- **API Base URL**: `http://tinyasr:9000/v1`

## Resource Usage

### Storage
- **Container**: ~500 MB
- **Models**: ~280 MB (downloaded on first run)
- **Total**: ~800 MB

### RAM
- **Idle**: ~200 MB
- **Processing**: ~500 MB - 1 GB (depending on audio length)
- **Recommended**: 2 GB available

### CPU
- **Idle**: < 1%
- **Processing**: 100-400% (1-4 cores)
- **Recommended**: 4 cores minimum

## Troubleshooting

### Container won't start

Check logs:
```bash
docker logs tinyasr-webservice
```

Common issues:
- Port 9000 already in use → Change port in settings
- Models directory permission error → Check PUID/PGID settings
- Out of memory → Increase Docker memory limit

### Models not downloading

The container auto-downloads models on first run. This may take 5-10 minutes.

Check progress:
```bash
docker logs -f tinyasr-webservice
```

Manual download:
```bash
docker exec tinyasr-webservice python /app/scripts/download_models.py
```

### Transcription errors

**"Audio too long":**
- Increase `MAX_AUDIO_DURATION` environment variable
- Default is 600 seconds (10 minutes)

**"Language not supported":**
- Check `SUPPORTED_LANGUAGES` includes your language
- Ensure language code is correct (en, de, fr, etc.)

**Slow performance:**
- Increase `MAX_WORKERS` (default: 4)
- Check CPU usage isn't throttled
- Ensure no other heavy containers running

### High memory usage

**Reduce memory footprint:**
- Lower `MODEL_IDLE_TIMEOUT` to unload models faster
- Reduce `SUPPORTED_LANGUAGES` to fewer languages
- Restart container to clear cached models

### Bazarr integration not working

**Check connectivity:**
```bash
docker exec bazarr curl http://tinyasr:9000/health
```

If fails:
- Ensure both containers on same network
- Use container name instead of IP
- Check firewall rules

**Bazarr error "Invalid API key":**
- TinyASR doesn't require API key
- Leave blank or enter any value in Bazarr

## Updating

### Automatic Updates

If using **Watchtower** or **Diun**, the container will auto-update when new versions are released.

### Manual Update

```bash
# Stop container
docker stop tinyasr-webservice

# Pull latest image
docker pull ghcr.io/zantag/tinyasr:latest

# Start container (or use Unraid UI)
docker start tinyasr-webservice
```

Or via Unraid UI:
1. Go to **Docker** tab
2. Click **Force Update** on TinyASR container
3. Wait for update to complete

## Backup

### Models Directory
```bash
# Backup models (280 MB)
tar -czf tinyasr-models-backup.tar.gz /mnt/user/appdata/tinyasr/models
```

### Configuration
```bash
# Backup config
cp -r /mnt/user/appdata/tinyasr/config /mnt/user/backups/tinyasr-config
```

## Uninstallation

1. **Stop container:**
   - Go to Docker tab
   - Click **Stop** on TinyASR container

2. **Remove container:**
   - Click **Remove** after stopping

3. **Remove data (optional):**
   ```bash
   rm -rf /mnt/user/appdata/tinyasr
   ```

## Support

- **GitHub Issues**: https://github.com/zantag/tinyasr/issues
- **Unraid Forums**: Tag `@zantag`
- **Documentation**: https://github.com/zantag/tinyasr/tree/main/docs

## Advanced Configuration

### Custom Network

Place container on custom network:

```yaml
networks:
  media:
    external: true
```

### Resource Limits

Limit CPU and memory:

```yaml
deploy:
  resources:
    limits:
      cpus: '4'
      memory: 2G
    reservations:
      cpus: '2'
      memory: 1G
```

### Reverse Proxy (nginx)

Access via subdomain:

```nginx
server {
    listen 443 ssl;
    server_name asr.yourdomain.com;
    
    location / {
        proxy_pass http://[UNRAID-IP]:9000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## FAQ

**Q: Does this require a GPU?**  
A: No, TinyASR runs on CPU only.

**Q: What's the accuracy compared to Whisper?**  
A: TinyASR has competitive accuracy with much smaller model sizes. See benchmarks at https://dkaraush.github.io/tinyasr/benchmark.html

**Q: Can I add more languages?**  
A: Yes, download additional models from HuggingFace and add language codes to `SUPPORTED_LANGUAGES`.

**Q: Does it work with Plex/Emby/Jellyfin?**  
A: Through Bazarr integration, yes. Bazarr manages subtitles for all major media servers.

**Q: Can I use it without Bazarr?**  
A: Yes, it's a standalone API service. Use it via REST API or OpenAI SDK.

**Q: What audio formats are supported?**  
A: All formats FFmpeg can decode: MP3, WAV, FLAC, AAC, OGG, M4A, etc. Also extracts audio from video files (MP4, MKV, AVI, etc.).

---

**Version:** 0.1.0  
**Last Updated:** December 29, 2026  
**License:** Apache 2.0
