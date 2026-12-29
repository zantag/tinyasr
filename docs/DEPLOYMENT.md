# Deployment Guide

## Production Deployment

### Prerequisites

- Docker and Docker Compose
- At least 2 GB RAM
- 2 GB disk space for models
- Internet connection for initial model download

### Quick Production Setup

1. **Clone repository:**
```bash
git clone --recursive https://github.com/yourusername/tinyasr-webservice.git
cd tinyasr-webservice
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Build and start:**
```bash
docker-compose up -d
```

4. **Check status:**
```bash
docker-compose ps
docker-compose logs -f
```

5. **Test:**
```bash
curl http://localhost:9000/health
```

### Production Configuration

#### Environment Variables

```bash
# Server
HOST=0.0.0.0
PORT=9000
LOG_LEVEL=WARNING  # Use WARNING in production

# Models
MODEL_PATH=/app/models
DEFAULT_LANGUAGE=en
SUPPORTED_LANGUAGES=en,de,fr,es,ru,bg,ja,zh

# Limits
MAX_AUDIO_DURATION=600
MODEL_IDLE_TIMEOUT=300  # Unload models after 5 min idle

# Performance
MAX_WORKERS=4  # Adjust based on CPU cores
```

#### Reverse Proxy (Nginx)

```nginx
upstream tinyasr {
    server localhost:9000;
}

server {
    listen 80;
    server_name asr.yourdomain.com;
    
    client_max_body_size 100M;
    
    location / {
        proxy_pass http://tinyasr;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts for long transcriptions
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
```

#### SSL with Let's Encrypt

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d asr.yourdomain.com

# Auto-renew
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Docker Compose for Production

```yaml
version: '3.8'

services:
  tinyasr-webservice:
    build: .
    container_name: tinyasr-webservice
    restart: always
    ports:
      - "127.0.0.1:9000:9000"  # Bind to localhost only
    environment:
      - LOG_LEVEL=WARNING
      - MAX_AUDIO_DURATION=600
      - MODEL_IDLE_TIMEOUT=300
    volumes:
      - ./models:/app/models:ro  # Read-only models
    healthcheck:
      test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:9000/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 2G
        reservations:
          cpus: '2'
          memory: 1G
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### Monitoring

#### Health Checks

```bash
# Manual check
curl http://localhost:9000/health

# Automated monitoring with cron
*/5 * * * * curl -f http://localhost:9000/health || systemctl restart docker-compose@tinyasr
```

#### Logs

```bash
# View logs
docker-compose logs -f --tail=100

# Save logs to file
docker-compose logs > tinyasr-$(date +%Y%m%d).log
```

#### Metrics

```bash
# Container stats
docker stats tinyasr-webservice

# API metrics (requires implementation)
curl http://localhost:9000/metrics
```

### Backup and Restore

#### Backup models:
```bash
tar -czf models-backup-$(date +%Y%m%d).tar.gz models/
```

#### Restore models:
```bash
tar -xzf models-backup-20261229.tar.gz
```

### Updates

```bash
# Pull latest code
git pull

# Rebuild container
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Check logs
docker-compose logs -f
```

### Troubleshooting

#### Container won't start
```bash
# Check logs
docker-compose logs

# Verify models exist
docker-compose exec tinyasr-webservice ls -lh /app/models

# Check library
docker-compose exec tinyasr-webservice ldd /usr/local/lib/libtinyasr.so
```

#### High memory usage
```bash
# Check container stats
docker stats

# Adjust MODEL_IDLE_TIMEOUT to unload models faster
# Reduce SUPPORTED_LANGUAGES to fewer models
```

#### Slow transcriptions
```bash
# Increase MAX_WORKERS
# Upgrade to faster CPU
# Check Docker resource limits
```

### Security Considerations

1. **API Authentication**: Add API key authentication if exposing publicly
2. **Rate Limiting**: Implement rate limiting in reverse proxy
3. **Input Validation**: Service validates file size and duration
4. **Network Isolation**: Run in isolated Docker network
5. **Regular Updates**: Keep dependencies and base images updated

### Performance Tuning

#### CPU Optimization
```bash
# Set CPU affinity (Linux)
docker update --cpuset-cpus="0-3" tinyasr-webservice

# Or in docker-compose.yml
deploy:
  resources:
    limits:
      cpus: '4'
```

#### Memory Optimization
```bash
# Adjust model idle timeout
MODEL_IDLE_TIMEOUT=180  # 3 minutes

# Limit concurrent requests in nginx
limit_req_zone $binary_remote_addr zone=asr:10m rate=5r/s;
limit_req zone=asr burst=10;
```

### Integration Examples

#### Python Client
```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:9000/v1",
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

#### cURL Example
```bash
curl -X POST http://localhost:9000/v1/audio/transcriptions \
  -F "file=@audio.mp3" \
  -F "model=whisper-1" \
  -F "response_format=srt" \
  -F "language=en"
```

#### Node.js Client
```javascript
const OpenAI = require('openai');
const fs = require('fs');

const client = new OpenAI({
  baseURL: 'http://localhost:9000/v1',
  apiKey: 'unused'
});

async function transcribe() {
  const file = fs.createReadStream('audio.mp3');
  const transcript = await client.audio.transcriptions.create({
    file: file,
    model: 'whisper-1',
    response_format: 'srt'
  });
  console.log(transcript);
}

transcribe();
```

## Support

For issues and questions:
- GitHub Issues: https://github.com/yourusername/tinyasr-webservice/issues
- Documentation: https://github.com/yourusername/tinyasr-webservice/docs
