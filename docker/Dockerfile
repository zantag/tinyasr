# Multi-stage Dockerfile for TinyASR WebService
# Stage 1: Rust builder - compile libtinyasr.so
FROM rust:1.100-slim AS rust-builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Clone TinyASR repository
RUN git clone https://github.com/dkaraush/tinyasr.git

# Build TinyASR library with C API
WORKDIR /build/tinyasr
RUN cargo build --release --features c-api

# Stage 2: Python environment with models
FROM python:3.11-slim AS final

WORKDIR /app

# Install system dependencies (FFmpeg for PyAV)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libavcodec-dev \
    libavformat-dev \
    libavutil-dev \
    libswresample-dev \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Copy TinyASR library from builder
COPY --from=rust-builder /build/tinyasr/target/release/libtinyasr.so /usr/local/lib/
COPY --from=rust-builder /build/tinyasr/include/ /usr/local/include/tinyasr/

# Update library cache
RUN ldconfig

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ /app/app/

# Create models directory
RUN mkdir -p /app/models

# Download models (placeholder script - will be replaced with actual download)
# This would download from HuggingFace in production
COPY scripts/download_models.py /app/scripts/
# RUN python /app/scripts/download_models.py

# Expose port
EXPOSE 9000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:9000/health')"

# Run application
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "9000"]
