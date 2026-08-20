# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-08-20

### Added
- **Modular Package Structure**: Created `avi_to_mp4` package containing `converter.py`, `cli.py`, and public API in `__init__.py`.
- **Command-Line Interface (CLI)**: Full argument parser supporting `-s/--source`, `-d/--dest`, `-r/--recursive`, `-w/--workers`, `-q/--crf`, `-p/--preset`, `-b/--audio-bitrate`, `--no-overwrite`, `-n/--dry-run`, `--ffmpeg-path`, `--interactive`, and `--verbose`.
- **Multi-Threaded Batch Conversion**: Added parallel conversion workers using `concurrent.futures.ThreadPoolExecutor` for significant performance gains on multi-core processors.
- **Recursive Directory Traversal**: Added `--recursive` mode that scans subdirectories and replicates folder hierarchy in destination.
- **Interactive Fallback**: User-friendly interactive prompts when launched without CLI arguments or on double-click.
- **Dry-Run Simulation**: Ability to preview files and proposed conversions without running FFmpeg.
- **Robust Error Handling**: Real-time error capture from FFmpeg stderr with detailed summary reporting.
- **Zero Mandatory Python Dependencies**: Implemented using pure Python standard library.
- **Unit & Integration Test Suite**: 26 automated unit tests covering file discovery, CLI parser, subprocess error handling, parallel execution, and dry run modes.
- **Cross-Platform GitHub Actions CI**: Automated testing across Ubuntu, Windows, and macOS on Python 3.8 through 3.14.
- **Comprehensive Documentation Suite**: Added `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `docs/API.md`, and `docs/CLI.md`.
- **Packaging & Configuration**: Added `pyproject.toml`, `.editorconfig`, `.gitattributes`, `.gitignore`, and GitHub issue/PR templates.
