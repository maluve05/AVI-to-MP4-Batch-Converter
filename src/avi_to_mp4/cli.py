"""
Command-Line Interface for AVI to MP4 Batch Converter.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path
from typing import Optional

from . import __version__
from .converter import (
    BatchConverter,
    ConversionConfig,
    ConversionResult,
    FFmpegNotFoundError,
    FileConversionStatus,
)


def setup_logger(verbose: bool = False) -> None:
    """Configure logging format and level."""
    log_level = logging.DEBUG if verbose else logging.INFO
    format_str = "[%(levelname)s] %(message)s" if verbose else "%(message)s"
    logging.basicConfig(level=log_level, format=format_str, force=True)


def build_parser() -> argparse.ArgumentParser:
    """Construct command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="avi-to-mp4",
        description="Fast, robust batch converter from AVI to MP4 using FFmpeg.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic batch conversion
  avi-to-mp4 -s ./videos -d ./converted

  # Multi-threaded conversion (4 workers) with recursive directory scanning
  avi-to-mp4 -s ./videos -d ./converted -r -w 4

  # High-quality preset with custom CRF
  avi-to-mp4 -s ./videos -d ./converted -q 18 -p slow -b 320k

  # Dry run (preview without converting)
  avi-to-mp4 -s ./videos -d ./converted --dry-run
""",
    )

    parser.add_argument(
        "-s",
        "--source",
        type=str,
        default=None,
        help="Path to source directory containing .avi files.",
    )
    parser.add_argument(
        "-d",
        "--dest",
        type=str,
        default=None,
        help="Path to destination directory for .mp4 files (defaults to <source>_Converted).",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="Recursively scan subdirectories for AVI files.",
    )
    parser.add_argument(
        "-w",
        "--workers",
        type=int,
        default=1,
        help="Number of parallel worker threads for conversion (default: 1).",
    )
    parser.add_argument(
        "-q",
        "--crf",
        type=int,
        default=23,
        help="Constant Rate Factor for x264 video quality (0-51, lower is higher quality, default: 23).",
    )
    parser.add_argument(
        "-p",
        "--preset",
        type=str,
        default="medium",
        choices=[
            "ultrafast",
            "superfast",
            "veryfast",
            "faster",
            "fast",
            "medium",
            "slow",
            "slower",
            "veryslow",
        ],
        help="FFmpeg x264 encoding preset (default: medium).",
    )
    parser.add_argument(
        "-b",
        "--audio-bitrate",
        type=str,
        default="192k",
        help="AAC audio bitrate (e.g. 128k, 192k, 320k, default: 192k).",
    )
    parser.add_argument(
        "--no-overwrite",
        action="store_true",
        help="Skip files if destination .mp4 already exists.",
    )
    parser.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="Simulate conversion without executing FFmpeg.",
    )
    parser.add_argument(
        "--ffmpeg-path",
        type=str,
        default="ffmpeg",
        help="Custom path to FFmpeg binary (default: ffmpeg).",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Force interactive prompt mode.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose / debug output.",
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="Show version information and exit.",
    )

    return parser


def prompt_interactive() -> tuple[str, str, bool]:
    """Prompt the user interactively for folders when not supplied via CLI arguments."""
    print("=" * 55)
    print("       🎬 AVI to MP4 Batch Converter (Interactive)")
    print("=" * 55)

    while True:
        source = input("\nEnter source folder containing AVI files: ").strip().strip('"').strip("'")
        if not source:
            print("❌ Source folder cannot be empty. Please try again.")
            continue
        source_path = Path(source)
        if not source_path.exists():
            print(f"❌ Directory does not exist: {source_path}")
            continue
        if not source_path.is_dir():
            print(f"❌ Path is not a directory: {source_path}")
            continue
        break

    default_dest = str(source_path.parent / f"{source_path.name}_Converted")
    dest_input = input(f"Enter destination folder [{default_dest}]: ").strip().strip('"').strip("'")
    dest = dest_input if dest_input else default_dest

    rec_input = input("Scan subdirectories recursively? (y/N): ").strip().lower()
    recursive = rec_input in ("y", "yes", "true", "1")

    print()
    return source, dest, recursive


def progress_reporter(status: FileConversionStatus, completed: int, total: int) -> None:
    """Format and print real-time conversion progress."""
    percent = (completed / total) * 100 if total > 0 else 100
    if status.skipped:
        badge = "⏭️  [SKIPPED]"
        details = f"{status.input_path.name} (already exists)"
    elif status.success:
        badge = "✅ [SUCCESS]"
        details = (
            f"{status.input_path.name} -> {status.output_path.name} "
            f"({status.duration_seconds:.2f}s)"
        )
    else:
        badge = "❌ [FAILED ]"
        details = f"{status.input_path.name} - Error: {status.error_message}"

    print(f"[{completed:>{len(str(total))}}/{total}] ({percent:5.1f}%) {badge} {details}")


def main(argv: Optional[list[str]] = None) -> int:
    """Main CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)

    setup_logger(verbose=args.verbose)

    source_dir = args.source
    dest_dir = args.dest
    recursive = args.recursive

    # Determine if interactive mode is triggered
    if args.interactive or (source_dir is None and sys.stdin.isatty()):
        source_dir, dest_dir, recursive = prompt_interactive()
    elif source_dir is None:
        parser.print_help()
        print(
            "\n❌ Error: Source directory (-s/--source) is required in"
            " non-interactive mode.",
            file=sys.stderr,
        )
        return 2

    if dest_dir is None:
        src_p = Path(source_dir)
        dest_dir = str(src_p.parent / f"{src_p.name}_Converted")

    config = ConversionConfig(
        video_codec="libx264",
        audio_codec="aac",
        crf=args.crf,
        preset=args.preset,
        audio_bitrate=args.audio_bitrate,
        overwrite=not args.no_overwrite,
        recursive=recursive,
        workers=args.workers,
        dry_run=args.dry_run,
        ffmpeg_path=args.ffmpeg_path,
    )

    try:
        config.validate()
    except ValueError as e:
        print(f"❌ Configuration error: {e}", file=sys.stderr)
        return 2

    converter = BatchConverter(config=config)

    # Check FFmpeg availability unless dry run
    if not config.dry_run:
        ffmpeg_ok, ffmpeg_info = converter.check_ffmpeg()
        if not ffmpeg_ok:
            print("\n❌ FFmpeg Error:", file=sys.stderr)
            print(f"   {ffmpeg_info}", file=sys.stderr)
            print(
                "\n💡 Please install FFmpeg and make sure it is in your"
                " system PATH.",
                file=sys.stderr,
            )
            print("   - Windows (winget): winget install Gyan.FFmpeg", file=sys.stderr)
            print("   - Windows (scoop):  scoop install ffmpeg", file=sys.stderr)
            print("   - macOS (brew):     brew install ffmpeg", file=sys.stderr)
            print("   - Linux (Ubuntu):   sudo apt install ffmpeg", file=sys.stderr)
            return 1

    print("=" * 55)
    print("       🎬 AVI to MP4 Batch Converter")
    print("=" * 55)
    print(f"Source Folder:       {source_dir}")
    print(f"Destination Folder:  {dest_dir}")
    print(f"Recursive:           {recursive}")
    print(f"Workers:             {config.workers}")
    print(f"Quality (CRF):       {config.crf} (Preset: {config.preset})")
    print(f"Audio Bitrate:       {config.audio_bitrate}")
    print(f"Dry Run:             {config.dry_run}")
    print("=" * 55)
    print("Scanning for AVI files...")

    try:
        result = converter.convert_all(
            source_folder=source_dir,
            dest_folder=dest_dir,
            progress_callback=progress_reporter,
        )
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        return 1
    except FFmpegNotFoundError as e:
        print(f"\n❌ FFmpeg Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n⚠️  Conversion interrupted by user.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}", file=sys.stderr)
        return 1

    print("\n" + result.summary())

    if result.failed_files > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
