# TinyASR WebService - Deployment Checklist

## Pre-Deployment

### GitHub Repository Setup

- [ ] Create GitHub repository: `github.com/zantag/tinyasr`
- [ ] Push code to repository
- [ ] Enable GitHub Actions
- [ ] Enable GitHub Packages (Container Registry)
- [ ] Set repository description: "Lightweight ASR web service using TinyASR models - OpenAI-compatible API for Bazarr"
- [ ] Add topics: `asr`, `speech-recognition`, `subtitles`, `bazarr`, `tinyasr`, `docker`, `unraid`, `openai-api`
- [ ] Set repository visibility: Public
- [ ] Add LICENSE file (Apache 2.0) ✅
- [ ] Add .gitignore ✅

### Documentation

- [ ] README.md with badges and links ✅
- [ ] docs/DEPLOYMENT.md ✅
- [ ] docs/BAZARR_INTEGRATION.md ✅
- [ ] BUILD_AND_TEST.md ✅
- [ ] unraid/README.md ✅
- [ ] CHANGELOG.md ✅
- [ ] PROJECT_SUMMARY.md ✅

### GitHub Settings

- [ ] Enable Issues
- [ ] Enable Discussions
- [ ] Set up issue templates ✅
- [ ] Set up PR template ✅
- [ ] Enable Dependabot ✅
- [ ] Add repository icon (256x256 PNG)

## Docker Build

### GitHub Actions

- [ ] GitHub Actions workflow created ✅ (`.github/workflows/docker-build.yml`)
- [ ] Workflow triggers on:
  - [x] Push to main
  - [x] Push to develop
  - [x] Tags (v*)
  - [x] Manual dispatch
- [ ] Multi-platform build (amd64, arm64)
- [ ] Push to ghcr.io on success

### First Build

```bash
# Trigger first build
git tag v0.1.0
git push origin v0.1.0
```

Expected result:
- ✅ Image: `ghcr.io/zantag/tinyasr:latest`
- ✅ Image: `ghcr.io/zantag/tinyasr:0.1.0`
- ✅ Image: `ghcr.io/zantag/tinyasr:0.1`
- ✅ Image: `ghcr.io/zantag/tinyasr:0`

### Verify Build

```bash
# Pull image
docker pull ghcr.io/zantag/tinyasr:latest

# Test locally
docker run -d -p 9000:9000 ghcr.io/zantag/tinyasr:latest

# Health check
curl http://localhost:9000/health

# Verify response
# Expected: {"status":"healthy","version":"0.1.0",...}
```

## Unraid Setup

### Template Submission

- [ ] Create icon.png (256x256 or 512x512)
- [ ] Upload icon to repository (`.github/icon.png`)
- [ ] Update template XML with correct icon URL
- [ ] Test template locally
- [ ] Submit to Community Applications

**Submission steps:**
1. Fork https://github.com/Squidly271/AppFeed
2. Add `tinyasr-template.xml` to appropriate category
3. Create pull request
4. Wait for approval (usually 1-3 days)

### Template Testing

```bash
# Test XML template
docker run --rm \
  -v /path/to/unraid/tinyasr-template.xml:/tmp/template.xml \
  unraid/template-validator /tmp/template.xml
```

Verify:
- [ ] All ports defined
- [ ] All volumes defined
- [ ] All environment variables documented
- [ ] Icon URL accessible
- [ ] WebUI URL correct
- [ ] Support URL correct

## Testing

### Manual Tests

- [ ] **Health endpoint**
  ```bash
  curl http://localhost:9000/health
  ```

- [ ] **Transcribe audio (JSON)**
  ```bash
  curl -X POST http://localhost:9000/v1/audio/transcriptions \
    -F "file=@test.mp3" \
    -F "model=whisper-1" \
    -F "response_format=json"
  ```

- [ ] **Transcribe audio (SRT)**
  ```bash
  curl -X POST http://localhost:9000/v1/audio/transcriptions \
    -F "file=@test.mp3" \
    -F "model=whisper-1" \
    -F "response_format=srt"
  ```

- [ ] **Auto language detection**
  ```bash
  # Test with non-English audio
  curl -X POST http://localhost:9000/v1/audio/transcriptions \
    -F "file=@german-audio.mp3" \
    -F "model=whisper-1"
  ```

- [ ] **Swagger UI**: `http://localhost:9000/docs`

### Integration Tests

- [ ] **Bazarr integration**
  1. Deploy both containers
  2. Configure Bazarr ASR endpoint
  3. Add test video
  4. Trigger subtitle generation
  5. Verify subtitle file created

- [ ] **OpenAI SDK compatibility**
  ```python
  from openai import OpenAI
  client = OpenAI(base_url="http://localhost:9000/v1", api_key="unused")
  with open("test.mp3", "rb") as f:
      result = client.audio.transcriptions.create(model="whisper-1", file=f)
  print(result.text)
  ```

### Performance Tests

- [ ] **Short audio** (< 10 seconds)
  - Transcription time: < 1 second
  - Memory usage: < 500 MB

- [ ] **Medium audio** (1-5 minutes)
  - Transcription time: < 30 seconds
  - Memory usage: < 1 GB

- [ ] **Long audio** (5-10 minutes)
  - Transcription time: < 60 seconds
  - Memory usage: < 1.5 GB

- [ ] **Multiple concurrent requests**
  - 5 simultaneous requests
  - No crashes or errors
  - Reasonable response times

### Model Tests

- [ ] **Model auto-download**
  - Start fresh container
  - Verify models download on first request
  - Check logs for download progress

- [ ] **Model loading**
  - Request for each supported language
  - Verify correct model loads
  - Check model switching works

- [ ] **Model unloading**
  - Set `MODEL_IDLE_TIMEOUT=30`
  - Wait 30 seconds after request
  - Verify model unloads (memory decreases)

## Documentation

### Screenshots

- [ ] Swagger UI screenshot
- [ ] Bazarr configuration screenshot
- [ ] Unraid template screenshot
- [ ] Health check response screenshot

### Video Demo (Optional)

- [ ] Screen recording of:
  - Installing from Unraid
  - Configuring Bazarr
  - Generating subtitles
  - Upload to YouTube/repository

## Community

### Announcements

- [ ] **Reddit** - r/unraid, r/selfhosted
  - Post about new container
  - Explain benefits vs Whisper
  - Link to documentation

- [ ] **Unraid Forums**
  - Create support thread
  - Announce in Docker Containers section

- [ ] **GitHub Discussions**
  - Create welcome post
  - Pin important topics
  - Enable Q&A category

### Support Channels

- [ ] Monitor GitHub Issues daily
- [ ] Check Unraid forum thread weekly
- [ ] Respond to discussions promptly

## Monitoring

### GitHub

- [ ] Watch for build failures
- [ ] Monitor issue reports
- [ ] Track download statistics
- [ ] Review security alerts

### Docker Hub / GHCR

- [ ] Monitor pull statistics
- [ ] Watch for security vulnerabilities
- [ ] Keep images up to date

## Maintenance

### Regular Tasks

**Weekly:**
- [ ] Check for dependency updates
- [ ] Review and respond to issues
- [ ] Monitor build status

**Monthly:**
- [ ] Update TinyASR submodule if new version
- [ ] Review and update documentation
- [ ] Check for Python dependency updates
- [ ] Test with latest Bazarr version

**Quarterly:**
- [ ] Performance benchmarking
- [ ] Security audit
- [ ] User feedback review

### Version Updates

When releasing new version:

1. [ ] Update CHANGELOG.md
2. [ ] Update version in pyproject.toml
3. [ ] Update version in app/__init__.py
4. [ ] Commit changes
5. [ ] Create git tag: `git tag v0.x.0`
6. [ ] Push tag: `git push origin v0.x.0`
7. [ ] GitHub Actions builds and publishes automatically
8. [ ] Create GitHub Release with notes
9. [ ] Announce in community channels

## Post-Deployment

### Day 1

- [ ] Monitor logs for errors
- [ ] Check GitHub Actions build status
- [ ] Verify image is pullable
- [ ] Test fresh installation

### Week 1

- [ ] Monitor issue reports
- [ ] Collect user feedback
- [ ] Fix critical bugs quickly
- [ ] Update documentation based on questions

### Month 1

- [ ] Analyze usage statistics
- [ ] Review performance metrics
- [ ] Plan feature roadmap
- [ ] Consider additional languages

## Success Metrics

### Technical

- [ ] Container build success rate > 95%
- [ ] API uptime > 99%
- [ ] Average response time < 2s per minute of audio
- [ ] Memory usage < 2 GB peak

### Community

- [ ] GitHub stars > 100 (first month)
- [ ] Docker pulls > 1000 (first month)
- [ ] Issue response time < 24 hours
- [ ] User satisfaction > 4/5 stars

### Integration

- [ ] Working Bazarr integration confirmed by 10+ users
- [ ] Compatible with Unraid 6.11+
- [ ] Zero critical bugs in production

## Rollback Plan

If critical issues found:

1. [ ] Pull problematic image
   ```bash
   docker pull ghcr.io/zantag/tinyasr:0.0.9  # Previous version
   ```

2. [ ] Update docker-compose.yml
   ```yaml
   image: ghcr.io/zantag/tinyasr:0.0.9
   ```

3. [ ] Notify users via:
   - GitHub Issues pinned post
   - Reddit post update
   - Unraid forum thread

4. [ ] Fix issue in develop branch

5. [ ] Test thoroughly

6. [ ] Release new patch version

## Notes

**Repository URL:** https://github.com/zantag/tinyasr  
**Container Registry:** ghcr.io/zantag/tinyasr  
**Documentation:** https://github.com/zantag/tinyasr/tree/main/docs  
**Support:** https://github.com/zantag/tinyasr/issues

---

**Last Updated:** December 29, 2026  
**Status:** Ready for deployment  
**Next Step:** Create GitHub repository and trigger first build
