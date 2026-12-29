# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial implementation of TinyASR WebService
- OpenAI-compatible `/v1/audio/transcriptions` endpoint
- Support for 8 pre-bundled languages (en, de, fr, es, ru, bg, ja, zh)
- Automatic language detection with TinyLID
- Hybrid subtitle segmentation (VAD + punctuation)
- Multiple response formats (JSON, text, SRT, VTT)
- Docker containerization with multi-stage build
- Bazarr integration documentation
- Python bindings for TinyASR C API using ctypes
- Audio processing with PyAV (supports all FFmpeg formats)
- Comprehensive API documentation with Swagger UI
- Health check endpoint

### Changed
- N/A (initial release)

### Deprecated
- N/A (initial release)

### Removed
- N/A (initial release)

### Fixed
- N/A (initial release)

### Security
- N/A (initial release)

## [0.1.0] - 2026-12-29

### Added
- Initial project setup
- FastAPI application skeleton
- Basic project structure

[Unreleased]: https://github.com/yourusername/tinyasr-webservice/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/yourusername/tinyasr-webservice/releases/tag/v0.1.0
