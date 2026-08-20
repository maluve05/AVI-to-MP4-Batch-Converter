"""
AVI to MP4 Batch Converter
A fast, reliable batch video converter using FFmpeg.
"""

from .converter import (
    BatchConverter,
    ConversionConfig,
    ConversionResult,
    FileConversionStatus,
    convert_avi_to_mp4,
)

__version__ = "1.0.0"
__author__ = "maluve05"
__all__ = [
    "BatchConverter",
    "ConversionConfig",
    "ConversionResult",
    "FileConversionStatus",
    "convert_avi_to_mp4",
    "__version__",
]
