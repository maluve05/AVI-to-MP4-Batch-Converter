# 🎬 AVI to MP4 Batch Converter

[![CI](https://github.com/maluve05/AVI-to-MP4-Batch-Converter/actions/workflows/ci.yml/badge.svg)](https://github.com/maluve05/AVI-to-MP4-Batch-Converter/actions/workflows/ci.yml)
[![Python Version](https://img.shields.io/badge/python-3.8%20%7C%203.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue.svg)](https://www.python.org/)
[![License: Unlicense](https://img.shields.io/badge/license-Unlicense-blue.svg)](https://unlicense.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)](https://github.com/maluve05/AVI-to-MP4-Batch-Converter)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

A fast, robust, multi-threaded batch video converter that transforms legacy `.avi` video files into universally compatible, modern `.mp4` (H.264 / AAC) files using FFmpeg.

Designed with **zero mandatory external Python dependencies**, flexible CLI arguments, interactive prompts for beginners, recursive directory traversal, and an importable Python API.

---

## 📑 Table of Contents

- [Features](#-features)
- [How It Works](#-how-it-works)
- [Prerequisites](#-prerequisites)
  - [FFmpeg Installation Guide](#ffmpeg-installation-guide)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
  - [1. Command-Line Interface](#1-command-line-interface)
  - [2. Interactive Mode](#2-interactive-mode-beginner-friendly)
  - [3. Python API](#3-python-api)
- [CLI Reference](#-cli-reference)
- [Advanced Examples](#-advanced-examples)
- [Project Architecture](#-project-architecture)
- [Development & Testing](#-development--testing)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🚀 Features

- ⚡ **Multi-Threaded Parallel Processing:** Convert multiple videos simultaneously using `--workers N` to maximize multi-core CPU utilization.
- 🌲 **Recursive Directory Scanning:** Preserve your directory hierarchy with `--recursive` (`-r`) to convert entire folder trees.
- 🎯 **Fine-Grained Quality Control:** Customize Constant Rate Factor (`--crf`, 0–51), x264 speed presets (`--preset`), and AAC audio bitrates (`--audio-bitrate`).
- 🛡️ **Safe & Non-Destructive:** Original AVI files are never altered or deleted. Prevents accidental overwrites with `--no-overwrite`.
- 🔍 **Dry-Run Simulation:** Test and preview all file operations before encoding with `--dry-run` (`-n`).
- 🤝 **Interactive Fallback:** Double-click or run without arguments to get guided interactive folder selection prompts.
- 📦 **Zero External Python Dependencies:** Runs using standard library Python only.
- 🧩 **Developer-Friendly API:** Easily embed the converter engine into other Python scripts, GUIs, or automation pipelines.

---

## 🔍 How It Works

```mermaid
flowchart TD
    A[Start] --> B[Validate FFmpeg Binary]
    B --> C[Scan Source Directory]
    C --> D{AVI Files Found?}
    D -- No --> E[Log Warning & Exit]
    D -- Yes --> F[Initialize Thread Pool / Workers]
    F --> G[Build FFmpeg Command (H.264 / AAC / CRF)]
    G --> H[Encode Video to Destination]
    H --> I{Success?}
    I -- Yes --> J[Log Success & Record Duration]
    I -- No --> K[Log Error & Record Stderr]
    J --> L[Aggregate Results & Display Summary]
    K --> L
    L --> M[Done]
```

---

## 🛠️ Prerequisites

1. **Python 3.8+**: Check your version by running `python --version`.
2. **FFmpeg**: The core media conversion engine.

### FFmpeg Installation Guide

Choose the command for your operating system:

#### 🪟 Windows
```powershell
# Using Windows Package Manager (Recommended)
winget install Gyan.FFmpeg

# Or using Scoop
scoop install ffmpeg

# Or using Chocolatey
choco install ffmpeg
```
> **Manual Installation:** Download a build from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) or [ffmpeg.org](https://ffmpeg.org/download.html), extract the archive, and add the `bin` directory containing `ffmpeg.exe` to your system `PATH`.

#### 🍎 macOS
```bash
brew install ffmpeg
```

#### 🐧 Linux (Debian / Ubuntu / Mint)
```bash
sudo apt update && sudo apt install -y ffmpeg
```

#### 🐧 Linux (Arch / Manjaro)
```bash
sudo pacman -S ffmpeg
```

#### 🐧 Linux (Fedora / RHEL)
```bash
sudo dnf install ffmpeg
```

To verify FFmpeg is correctly installed:
```bash
ffmpeg -version
```

---

## 📦 Installation

### Option 1: Install via pip (from source)
```bash
git clone https://github.com/maluve05/AVI-to-MP4-Batch-Converter.git
cd AVI-to-MP4-Batch-Converter
pip install .
```
This installs the `avi-to-mp4` executable directly into your PATH.

### Option 2: Clone and run directly (Portable)
```bash
git clone https://github.com/maluve05/AVI-to-MP4-Batch-Converter.git
cd AVI-to-MP4-Batch-Converter
python convert_avi.py --help
```

---

## 🏃 Quick Start

### 1. Command-Line Interface

Convert all `.avi` files from a source folder to a destination folder:

```bash
avi-to-mp4 -s "C:/MyVideos/OldAVI" -d "C:/MyVideos/ModernMP4"
```
*(Or `python convert_avi.py -s ... -d ...`)*

### 2. Interactive Mode (Beginner Friendly)

Simply launch the script without arguments in your terminal or double-click `convert_avi.py`:

```bash
python convert_avi.py
```

```text
=======================================================
       🎬 AVI to MP4 Batch Converter (Interactive)
=======================================================

Enter source folder containing AVI files: C:\Users\Username\Videos\RawAVI
Enter destination folder [C:\Users\Username\Videos\RawAVI_Converted]: 
Scan subdirectories recursively? (y/N): n

=======================================================
       🎬 AVI to MP4 Batch Converter
=======================================================
Source Folder:       C:\Users\Username\Videos\RawAVI
Destination Folder:  C:\Users\Username\Videos\RawAVI_Converted
Recursive:           False
Workers:             1
Quality (CRF):       23 (Preset: medium)
Audio Bitrate:       192k
Dry Run:             False
=======================================================
Scanning for AVI files...
[1/2] ( 50.0%) ✅ [SUCCESS] clip1.avi -> clip1.mp4 (2.14s)
[2/2] (100.0%) ✅ [SUCCESS] clip2.avi -> clip2.mp4 (1.89s)

=============================================
           CONVERSION SUMMARY
=============================================
Total Files Found:   2
Converted Success:   2
Skipped Files:       0
Failed Files:        0
Total Duration:      4.03s
=============================================
```

### 3. Python API

Use the converter directly in your Python applications:

```python
from avi_to_mp4 import convert_avi_to_mp4, ConversionConfig

# Simple conversion
result = convert_avi_to_mp4(
    source_folder="./raw_videos",
    dest_folder="./converted_videos",
    workers=4,
    crf=20,
)

print(f"Converted {result.successful_files}/{result.total_files} files in {result.elapsed_time:.1f}s")
```

For advanced API usage, see the [Python API Documentation](file:///c:/Users/malvi/OneDrive/Old/Desktop/Projects/Private/AVI-to-MP4-Batch-Converter/docs/API.md).

---

## ⚙️ CLI Reference

```text
usage: avi-to-mp4 [-h] [-s SOURCE] [-d DEST] [-r] [-w WORKERS] [-q CRF]
                  [-p {ultrafast,superfast,veryfast,faster,fast,medium,slow,slower,veryslow}]
                  [-b AUDIO_BITRATE] [--no-overwrite] [-n]
                  [--ffmpeg-path FFMPEG_PATH] [--interactive] [--verbose] [-v]
```

### Options Table

| Flag | Long Flag | Description | Default |
| :--- | :--- | :--- | :--- |
| `-s` | `--source` | Path to folder containing `.avi` files | *None (triggers prompt)* |
| `-d` | `--dest` | Destination directory for `.mp4` files | `<source>_Converted` |
| `-r` | `--recursive` | Recursively scan subfolders for AVI files | `False` |
| `-w` | `--workers` | Parallel worker threads for multi-core conversion | `1` |
| `-q` | `--crf` | Constant Rate Factor quality (`0`=lossless, `51`=worst) | `23` |
| `-p` | `--preset` | x264 speed/compression preset (`ultrafast` to `veryslow`) | `medium` |
| `-b` | `--audio-bitrate`| AAC audio bitrate (`128k`, `192k`, `320k`, etc.) | `192k` |
| | `--no-overwrite` | Skip conversion if the target `.mp4` file already exists | `False` |
| `-n` | `--dry-run` | Preview files to be converted without running FFmpeg | `False` |
| | `--ffmpeg-path` | Custom filepath to the `ffmpeg` executable | `ffmpeg` |
| | `--interactive` | Force interactive question/prompt mode | `False` |
| | `--verbose` | Output detailed debug information | `False` |
| `-v` | `--version` | Display version information and exit | |
| `-h` | `--help` | Display help message and exit | |

For complete CLI guides, see the [CLI Manual](file:///c:/Users/malvi/OneDrive/Old/Desktop/Projects/Private/AVI-to-MP4-Batch-Converter/docs/CLI.md).

---

## 💡 Advanced Examples

### Multi-Threaded Conversion (4x Speedup)
```bash
avi-to-mp4 -s ./my_archive -d ./converted_mp4 -w 4
```

### High-Quality Archive (Near Lossless)
```bash
avi-to-mp4 -s ./family_tapes -d ./digital_vault -q 18 -p slow -b 320k
```

### Fast Web Preview (Smaller size, fast encode)
```bash
avi-to-mp4 -s ./raw_footage -d ./web_previews -q 28 -p fast -b 128k
```

### Recursive Folder Tree Conversion
```bash
avi-to-mp4 -s ./nested_folder_tree -d ./converted_tree --recursive
```

### Test Run (Dry Run)
```bash
avi-to-mp4 -s ./videos -d ./output --dry-run
```

---

## 🏗️ Project Architecture

```text
AVI-to-MP4-Batch-Converter/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   ├── feature_request.md
│   │   └── config.yml
│   ├── workflows/
│   │   ├── ci.yml
│   │   └── lint.yml
│   ├── dependabot.yml
│   └── PULL_REQUEST_TEMPLATE.md
├── docs/
│   ├── API.md
│   └── CLI.md
├── src/
│   └── avi_to_mp4/
│       ├── __init__.py
│       ├── cli.py
│       └── converter.py
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   └── test_converter.py
├── .editorconfig
├── .gitattributes
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── convert_avi.py
├── LICENSE
├── pyproject.toml
├── README.md
├── requirements.txt
├── requirements-dev.txt
└── SECURITY.md
```

---

## 🧪 Development & Testing

### Set up Development Environment

```bash
# Clone repository
git clone https://github.com/maluve05/AVI-to-MP4-Batch-Converter.git
cd AVI-to-MP4-Batch-Converter

# Create and activate virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install in editable mode with development dependencies
pip install -e ".[dev]"
```

### Running Tests

Run the full test suite using Python's built-in `unittest` runner:
```bash
python -m unittest discover tests -v
```

Or with `pytest` and coverage:
```bash
pytest --cov=src/avi_to_mp4 --cov-report=term-missing
```

### Code Formatting and Linting

```bash
ruff check src/ tests/
mypy src/
```

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Please check out the [Contributing Guide](file:///c:/Users/malvi/OneDrive/Old/Desktop/Projects/Private/AVI-to-MP4-Batch-Converter/CONTRIBUTING.md) and [Code of Conduct](file:///c:/Users/malvi/OneDrive/Old/Desktop/Projects/Private/AVI-to-MP4-Batch-Converter/CODE_OF_CONDUCT.md).

---

## 📄 License

This project is released into the public domain under the [Unlicense](file:///c:/Users/malvi/OneDrive/Old/Desktop/Projects/Private/AVI-to-MP4-Batch-Converter/LICENSE). You are free to copy, modify, distribute, or use this software for any purpose, commercial or non-commercial.
