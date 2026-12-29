# GitHub Assets

This directory contains assets and automation for the GitHub repository.

## Workflows

### docker-build.yml
Automated Docker image build and push to GitHub Container Registry (ghcr.io).

**Triggers:**
- Push to `main` or `develop` branches
- Git tags matching `v*` (e.g., v0.1.0)
- Manual workflow dispatch

**Features:**
- Multi-platform build (linux/amd64, linux/arm64)
- Automatic versioning (latest, semantic versions)
- Build caching for faster builds
- Artifact attestation for security

**Usage:**
```bash
# Trigger build by pushing tag
git tag v0.1.0
git push origin v0.1.0

# Or manually via GitHub UI:
# Actions → docker-build → Run workflow
```

## Icon

**Required:** 256x256px PNG icon for Unraid template

**Location:** `.github/icon.png`

**Guidelines:**
- Simple, recognizable design
- Transparent or solid background
- Represents speech/audio/subtitles
- Works well at small sizes (64x64)

**Suggestions:**
- Microphone with sound waves
- Speech bubble with text lines
- Audio waveform
- Closed caption symbol [CC]

**Tools:**
- AI: DALL-E, Midjourney, Stable Diffusion
- Design: Figma, Canva, Adobe Illustrator
- Icons: The Noun Project, Icons8, Flaticon

## Issue Templates

Located in `.github/ISSUE_TEMPLATE/`:

- **bug_report.md** - For bug reports
- **feature_request.md** - For feature requests

## Pull Request Template

**pull_request_template.md** - Standard PR template with checklist

## Dependabot

**dependabot.yml** - Automated dependency updates for:
- GitHub Actions
- Docker base images
- Python packages

Updates checked weekly and submitted as PRs.

## Badges

For README.md:

```markdown
[![Docker Build](https://github.com/zantag/tinyasr/actions/workflows/docker-build.yml/badge.svg)](https://github.com/zantag/tinyasr/actions/workflows/docker-build.yml)
[![Docker Image](https://ghcr-badge.egpl.dev/zantag/tinyasr/latest_tag?trim=major&label=latest)](https://github.com/zantag/tinyasr/pkgs/container/tinyasr)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/zantag/tinyasr?style=social)](https://github.com/zantag/tinyasr/stargazers)
```
