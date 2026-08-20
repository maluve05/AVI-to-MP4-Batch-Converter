# 🖥️ CLI Usage Guide & Cheatsheet

The `avi-to-mp4` Command-Line Interface provides a powerful, multi-featured tool for video automation, batch processing, and script integration.

---

## 🚀 Basic Command Format

```bash
avi-to-mp4 -s <SOURCE_DIR> -d <DEST_DIR> [OPTIONS]
```

Or run via Python directly:
```bash
python convert_avi.py -s <SOURCE_DIR> -d <DEST_DIR> [OPTIONS]
```

---

## 📋 Complete Flags Reference

| Option | Flag | Argument | Description |
| :--- | :--- | :--- | :--- |
| **Source** | `-s`, `--source` | `<path>` | Directory containing `.avi` files to convert |
| **Destination** | `-d`, `--dest` | `<path>` | Output directory for `.mp4` files (defaults to `<source>_Converted`) |
| **Recursive** | `-r`, `--recursive` | *(none)* | Recursively scan subfolders and recreate folder hierarchy |
| **Parallel Workers** | `-w`, `--workers` | `<int>` | Number of parallel worker threads (e.g. `2`, `4`, `8`) |
| **Video Quality (CRF)** | `-q`, `--crf` | `<0-51>` | Constant Rate Factor (default: `23`). Lower = better quality |
| **Encoding Preset** | `-p`, `--preset` | `<preset>` | `ultrafast`, `superfast`, `veryfast`, `faster`, `fast`, `medium`, `slow`, `slower`, `veryslow` |
| **Audio Bitrate** | `-b`, `--audio-bitrate` | `<bitrate>` | Audio quality bitrate (e.g. `128k`, `192k`, `320k`, default: `192k`) |
| **No Overwrite** | `--no-overwrite` | *(none)* | Skip files if the output `.mp4` already exists in destination |
| **Dry Run** | `-n`, `--dry-run` | *(none)* | Scan and display files that would be converted without executing FFmpeg |
| **Custom FFmpeg** | `--ffmpeg-path` | `<path>` | Path to a specific `ffmpeg` executable binary |
| **Interactive** | `--interactive` | *(none)* | Launch interactive folder selection wizard |
| **Verbose** | `--verbose` | *(none)* | Show debug logs and granular FFmpeg details |
| **Version** | `-v`, `--version` | *(none)* | Show version string and exit |
| **Help** | `-h`, `--help` | *(none)* | Show help menu and exit |

---

## 🎯 Practical Recipes & Cheatsheet

### 1. Standard Conversion
Convert all AVI files in `C:\Videos` to `C:\Videos_Converted`:
```bash
avi-to-mp4 -s "C:\Videos"
```

### 2. Multi-Core Speedup (Recommended for large batches)
Utilize 4 parallel threads to convert 4 videos at a time:
```bash
avi-to-mp4 -s ./raw_clips -d ./converted_clips -w 4
```

### 3. Preserving Nested Folder Trees
Recursively scan all subdirectories inside `D:\FamilyArchive` and mirror the structure into `D:\FamilyArchive_MP4`:
```bash
avi-to-mp4 -s "D:\FamilyArchive" -d "D:\FamilyArchive_MP4" --recursive
```

### 4. High-Fidelity Archival (Visual Lossless)
Use CRF 18 with slow compression preset and high-fidelity 320kbps audio:
```bash
avi-to-mp4 -s ./masters -d ./archive -q 18 -p slow -b 320k
```

### 5. Fast Draft / Preview Encoding
Quickly compress videos for fast sharing or previews:
```bash
avi-to-mp4 -s ./raw_footage -d ./previews -q 28 -p ultrafast -b 128k
```

### 6. Safe Resume / Incremental Backup
Only convert new files, skipping any that have already been converted:
```bash
avi-to-mp4 -s ./source_dir -d ./dest_dir --no-overwrite
```

### 7. Simulation / Dry Run
Check which files will be detected and converted before running the actual encoding:
```bash
avi-to-mp4 -s ./incoming_videos -d ./output --dry-run
```

---

## 🔄 Exit Codes

The CLI follows standard POSIX process exit codes for integration into automated bash/PowerShell scripts:

| Exit Code | Meaning |
| :--- | :--- |
| `0` | All files converted successfully (or dry-run finished without errors). |
| `1` | One or more file conversions failed, or FFmpeg was not found. |
| `2` | Invalid CLI arguments, bad flags, or configuration validation error. |
| `130` | Process interrupted by user (`Ctrl+C`). |
