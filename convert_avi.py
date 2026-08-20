#!/usr/bin/env python3
"""
AVI to MP4 Batch Converter - Entrypoint Script.

Converts all .avi files in a source directory to .mp4 format using FFmpeg.
Can be executed directly from command line or imported as a module.
"""

import sys
from pathlib import Path

# Ensure src/ directory is on sys.path for direct execution without installation
current_dir = Path(__file__).resolve().parent
src_dir = current_dir / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from avi_to_mp4 import (  # noqa: E402
    BatchConverter,
    ConversionConfig,
    ConversionResult,
    convert_avi_to_mp4,
)
from avi_to_mp4.cli import main  # noqa: E402

__all__ = [
    "convert_avi_to_mp4",
    "BatchConverter",
    "ConversionConfig",
    "ConversionResult",
    "main",
]

if __name__ == "__main__":
    sys.exit(main())
