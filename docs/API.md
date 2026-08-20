# 📚 Python API Reference

The `avi_to_mp4` package provides a clean, modular Python API that can be imported and integrated into your own Python scripts, web applications, GUI tools, or automation pipelines.

---

## 📦 Importing the Package

```python
from avi_to_mp4 import (
    BatchConverter,
    ConversionConfig,
    ConversionResult,
    FileConversionStatus,
    convert_avi_to_mp4,
)
```

---

## ⚡ Quick Function: `convert_avi_to_mp4`

For simple batch conversion scripts, use the top-level `convert_avi_to_mp4` function:

```python
def convert_avi_to_mp4(
    source_folder: Union[str, Path],
    dest_folder: Union[str, Path],
    config: Optional[ConversionConfig] = None,
    **kwargs,
) -> ConversionResult:
```

### Example
```python
from avi_to_mp4 import convert_avi_to_mp4

# Run with default settings
result = convert_avi_to_mp4(
    source_folder="./raw_videos",
    dest_folder="./mp4_output",
)

print(result.summary())
```

### Passing keyword arguments
```python
result = convert_avi_to_mp4(
    source_folder="./raw_videos",
    dest_folder="./mp4_output",
    crf=18,
    preset="slow",
    audio_bitrate="320k",
    recursive=True,
    workers=4,
)
```

---

## ⚙️ Configuration: `ConversionConfig`

`ConversionConfig` is a dataclass defining all encoding and processing settings.

```python
@dataclass
class ConversionConfig:
    video_codec: str = "libx264"
    audio_codec: str = "aac"
    crf: Optional[int] = 23
    preset: Optional[str] = "medium"
    audio_bitrate: Optional[str] = "192k"
    overwrite: bool = True
    recursive: bool = False
    workers: int = 1
    dry_run: bool = False
    ffmpeg_path: str = "ffmpeg"
    extra_ffmpeg_args: List[str] = field(default_factory=list)
    extensions: Tuple[str, ...] = (".avi", ".AVI")
```

### Parameter Reference

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `video_codec` | `str` | `"libx264"` | Video encoder library (e.g. `libx264`, `libx265`, `h264_nvenc`) |
| `audio_codec` | `str` | `"aac"` | Audio encoder (e.g. `aac`, `mp3`, `copy`) |
| `crf` | `Optional[int]` | `23` | Constant Rate Factor (0-51). Lower values = higher quality. Set to `None` to omit. |
| `preset` | `Optional[str]` | `"medium"` | x264 preset: `ultrafast`, `superfast`, `veryfast`, `faster`, `fast`, `medium`, `slow`, `slower`, `veryslow` |
| `audio_bitrate`| `Optional[str]` | `"192k"` | AAC audio bitrate (e.g. `128k`, `192k`, `320k`) |
| `overwrite` | `bool` | `True` | Overwrite destination files if they already exist |
| `recursive` | `bool` | `False` | Recursively discover AVI files in subdirectories |
| `workers` | `int` | `1` | Number of simultaneous worker threads |
| `dry_run` | `bool` | `False` | Simulate discovery and commands without executing FFmpeg |
| `ffmpeg_path` | `str` | `"ffmpeg"` | Custom path to the `ffmpeg` executable binary |
| `extra_ffmpeg_args` | `List[str]` | `[]` | List of additional raw FFmpeg arguments (e.g. `["-vf", "scale=1280:720"]`) |
| `extensions` | `Tuple[str, ...]` | `(".avi", ".AVI")` | File extensions to match during scan |

---

## 🛠️ Engine: `BatchConverter`

The `BatchConverter` class manages file discovery, FFmpeg validation, and batch execution.

### Methods

#### `__init__(config: Optional[ConversionConfig] = None)`
Initializes the converter with the specified configuration.

#### `check_ffmpeg() -> Tuple[bool, Optional[str]]`
Validates that FFmpeg is installed and callable. Returns `(True, version_string)` or `(False, error_message)`.

#### `find_files(source_folder: Union[str, Path]) -> List[Path]`
Discovers all matching AVI files in the source directory.

#### `build_ffmpeg_command(input_file: Path, output_file: Path) -> List[str]`
Generates the exact FFmpeg command arguments list for converting a single file.

#### `convert_single_file(input_file: Path, dest_folder: Path, source_root: Optional[Path] = None) -> FileConversionStatus`
Converts an individual file and returns its `FileConversionStatus`.

#### `convert_all(source_folder: Union[str, Path], dest_folder: Union[str, Path], progress_callback: Optional[Callable] = None) -> ConversionResult`
Executes the batch conversion process across all discovered files.

---

## 📊 Result Models

### `ConversionResult`
```python
@dataclass
class ConversionResult:
    total_files: int
    successful_files: int
    failed_files: int
    skipped_files: int
    elapsed_time: float
    statuses: List[FileConversionStatus]

    @property
    def is_all_successful(self) -> bool: ...

    def summary(self) -> str: ...
```

### `FileConversionStatus`
```python
@dataclass
class FileConversionStatus:
    input_path: Path
    output_path: Path
    success: bool
    error_message: Optional[str] = None
    duration_seconds: float = 0.0
    skipped: bool = False
```

---

## 💡 Advanced Examples

### Custom Progress Callback (e.g., for GUI Progress Bar)

```python
from avi_to_mp4 import BatchConverter, ConversionConfig, FileConversionStatus

def on_progress(status: FileConversionStatus, completed: int, total: int):
    pct = (completed / total) * 100
    print(f"Progress: {pct:.1f}% ({completed}/{total}) - Just finished: {status.input_path.name}")

config = ConversionConfig(
    workers=2,
    crf=20,
    preset="fast",
)

converter = BatchConverter(config)
result = converter.convert_all(
    source_folder="./inputs",
    dest_folder="./outputs",
    progress_callback=on_progress,
)
```

### Custom FFmpeg Path & Extra Filters

```python
from avi_to_mp4 import BatchConverter, ConversionConfig

config = ConversionConfig(
    ffmpeg_path=r"C:\CustomTools\ffmpeg\bin\ffmpeg.exe",
    extra_ffmpeg_args=["-vf", "yadif", "-movflags", "+faststart"],
)

converter = BatchConverter(config)
result = converter.convert_all("./source", "./dest")
```
