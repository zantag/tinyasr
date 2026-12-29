#!/usr/bin/env python3
"""Download TinyASR models from HuggingFace."""

import logging
import sys
from pathlib import Path
from urllib import request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# HuggingFace repository
REPO = "TelegramMessenger/TinyASR"
BASE_URL = f"https://huggingface.co/{REPO}/resolve/main"

# Models to download
MODELS = {
    "tinylid.bin": "models/tinylid.bin",
    "silero_vad.onnx": "models/silero_vad.onnx",
    "en.tzf.gz": "models/multilang/en.tzf.gz",
    "de.tzf.gz": "models/multilang/de.tzf.gz",
    "fr.tzf.gz": "models/multilang/fr.tzf.gz",
    "es.tzf.gz": "models/multilang/es.tzf.gz",
    "ru.tzf.gz": "models/multilang/ru.tzf.gz",
    "bg.tzf.gz": "models/multilang/bg.tzf.gz",
    "ja.tzf.gz": "models/multilang/ja.tzf.gz",
    "zh.tzf.gz": "models/multilang/zh.tzf.gz",
}


def download_file(url: str, dest: Path) -> None:
    """Download file with progress."""
    logger.info(f"Downloading {url}")
    
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        
        def report_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            percent = min(100, downloaded * 100 // total_size)
            sys.stdout.write(f"\r  Progress: {percent}%")
            sys.stdout.flush()
        
        request.urlretrieve(url, dest, reporthook=report_progress)
        sys.stdout.write("\n")
        logger.info(f"  Downloaded to {dest}")
    
    except Exception as e:
        logger.error(f"  Failed to download: {e}")
        raise


def main():
    """Download all models."""
    models_dir = Path("/app/models")
    models_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Downloading models to {models_dir}")
    
    for filename, remote_path in MODELS.items():
        url = f"{BASE_URL}/{remote_path}"
        dest = models_dir / filename
        
        if dest.exists():
            logger.info(f"Skipping {filename} (already exists)")
            continue
        
        try:
            download_file(url, dest)
        except Exception as e:
            logger.error(f"Failed to download {filename}: {e}")
            # Continue with other downloads
    
    logger.info("Model download complete!")
    
    # List downloaded files
    logger.info("\nDownloaded files:")
    for file in models_dir.rglob("*"):
        if file.is_file():
            size_mb = file.stat().st_size / (1024 * 1024)
            logger.info(f"  {file.relative_to(models_dir)}: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
