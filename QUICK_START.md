# TinyASR WebService - Quick Start Guide

## 🚀 Fastest Way to Get Started

### Docker (1 command)

```bash
docker run -d \
  --name tinyasr \
  -p 9000:9000 \
  -v tinyasr-models:/app/models \
  ghcr.io/zantag/tinyasr:latest
```

Access API: `http://localhost:9000/docs`

### Docker Compose (2 commands)

```bash
# Download compose file
wget https://raw.githubusercontent.com/zantag/tinyasr/main/docker-compose.yml

# Start
docker-compose up -d
```

### Unraid (3 clicks)

1. Open **Community Applications**
2. Search **"TinyASR"**
3. Click **Install**

## 🧪 Test It

```bash
# Health check
curl http://localhost:9000/health

# Transcribe audio
curl -X POST http://localhost:9000/v1/audio/transcriptions \
  -F "file=@your-audio.mp3" \
  -F "model=whisper-1" \
  -F "response_format=srt"
```

## 📺 Use with Bazarr

**In Bazarr:**
1. Settings → Subtitles → Speech Recognition
2. API URL: `http://tinyasr:9000/v1`
3. Model: `whisper-1`
4. Save

Done! Bazarr will now auto-generate subtitles.

## 🐍 Use with Python

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:9000/v1",
    api_key="unused"
)

with open("audio.mp3", "rb") as f:
    result = client.audio.transcriptions.create(
        model="whisper-1",
        file=f,
        response_format="srt"
    )

print(result)
```

## 📖 Full Documentation

- **[README](README.md)** - Overview and features
- **[Deployment](docs/DEPLOYMENT.md)** - Production setup
- **[Bazarr Integration](docs/BAZARR_INTEGRATION.md)** - Detailed integration guide
- **[Unraid](unraid/README.md)** - Unraid-specific instructions
- **[Build Guide](BUILD_AND_TEST.md)** - Build from source

## 💬 Get Help

- **Issues:** https://github.com/zantag/tinyasr/issues
- **Discussions:** https://github.com/zantag/tinyasr/discussions

## 🌟 Star the Repo!

If you find this useful, please star ⭐ the repository!

https://github.com/zantag/tinyasr
