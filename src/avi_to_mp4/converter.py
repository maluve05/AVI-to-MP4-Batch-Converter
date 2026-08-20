"""
Core conversion module for AVI to MP4 batch conversion.
"""

from __future__ import annotations

import concurrent.futures
import logging
import os
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional, Sequence

logger = logging.getLogger("avi_to_mp4")


@dataclass
class ConversionConfig:
    """Configuration options for AVI to MP4 conversion."""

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
    extra_ffmpeg_args: list[str] = field(default_factory=list)
    extensions: tuple[str, ...] = (".avi", ".AVI")

    def validate(self) -> None:
        """Validate configuration settings."""
        if self.crf is not None and not (0 <= self.crf <= 51):
            raise ValueError(f"CRF must be between 0 and 51, got {self.crf}")
        valid_presets = {
            "ultrafast",
            "superfast",
            "veryfast",
            "faster",
            "fast",
            "medium",
            "slow",
            "slower",
            "veryslow",
        }
        if self.preset is not None and self.preset.lower() not in valid_presets:
            raise ValueError(
                f"Invalid preset '{self.preset}'. Must be one of: {', '.join(sorted(valid_presets))}"
            )
        if self.workers < 1:
            raise ValueError(f"Workers must be at least 1, got {self.workers}")


@dataclass
class FileConversionStatus:
    """Status record for an individual file conversion."""

    input_path: Path
    output_path: Path
    success: bool
    error_message: Optional[str] = None
    duration_seconds: float = 0.0
    skipped: bool = False


@dataclass
class ConversionResult:
    """Aggregated results from a batch conversion run."""

    total_files: int
    successful_files: int
    failed_files: int
    skipped_files: int
    elapsed_time: float
    statuses: list[FileConversionStatus] = field(default_factory=list)

    @property
    def is_all_successful(self) -> bool:
        """Return True if all files were converted successfully without failures."""
        return self.failed_files == 0 and (
            self.successful_files + self.skipped_files
        ) == self.total_files

    def summary(self) -> str:
        """Generate a human-readable summary string."""
        lines = [
            "=" * 45,
            "           CONVERSION SUMMARY",
            "=" * 45,
            f"Total Files Found:   {self.total_files}",
            f"Converted Success:   {self.successful_files}",
            f"Skipped Files:       {self.skipped_files}",
            f"Failed Files:        {self.failed_files}",
            f"Total Duration:      {self.elapsed_time:.2f}s",
            "=" * 45,
        ]
        return "\n".join(lines)


class FFmpegNotFoundError(FileNotFoundError):
    """Raised when FFmpeg executable is not found on the system."""

    pass


class BatchConverter:
    """
    Main engine for discovering and batch converting AVI files to MP4.
    """

    def __init__(self, config: Optional[ConversionConfig] = None):
        self.config = config or ConversionConfig()
        self.config.validate()

    def check_ffmpeg(self) -> tuple[bool, str | None]:
        """
        Verify that FFmpeg is available.

        Returns:
            Tuple of (is_available, version_string_or_error)
        """
        # If dry run is enabled, FFmpeg check is bypassed
        if self.config.dry_run:
            return True, "Dry-run mode (FFmpeg check skipped)"

        ffmpeg_bin = self.config.ffmpeg_path
        if shutil.which(ffmpeg_bin) is None and not Path(ffmpeg_bin).is_file():
            return (
                False,
                f"FFmpeg executable '{ffmpeg_bin}' was not found in PATH"
                " or at specified location.",
            )

        try:
            res = subprocess.run(
                [ffmpeg_bin, "-version"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True,
            )
            first_line = res.stdout.splitlines()[0] if res.stdout else "FFmpeg found"
            return True, first_line
        except Exception as e:
            return False, f"Error executing FFmpeg: {e}"

    def find_files(self, source_folder: str | Path) -> list[Path]:
        """
        Locate all matching AVI files in the source directory.

        Args:
            source_folder: Directory to search in.

        Returns:
            List of Path objects for found files.
        """
        source_path = Path(source_folder)
        if not source_path.exists():
            raise FileNotFoundError(f"Source folder does not exist: {source_path}")
        if not source_path.is_dir():
            raise NotADirectoryError(f"Source path is not a directory: {source_path}")

        found: list[Path] = []
        extensions = tuple(ext.lower() for ext in self.config.extensions)

        if self.config.recursive:
            iterator = source_path.rglob("*")
        else:
            iterator = source_path.glob("*")

        for item in iterator:
            if item.is_file() and item.suffix.lower() in extensions:
                found.append(item)

        # Sort files deterministically
        return sorted(found)

    def build_ffmpeg_command(self, input_file: Path, output_file: Path) -> list[str]:
        """
        Construct the FFmpeg command list for a specific file conversion.
        """
        cmd: list[str] = [
            self.config.ffmpeg_path,
            "-i",
            str(input_file),
            "-c:v",
            self.config.video_codec,
        ]

        if self.config.crf is not None:
            cmd.extend(["-crf", str(self.config.crf)])

        if self.config.preset is not None:
            cmd.extend(["-preset", self.config.preset])

        cmd.extend(["-c:a", self.config.audio_codec])

        if self.config.audio_bitrate is not None:
            cmd.extend(["-b:a", self.config.audio_bitrate])

        if self.config.overwrite:
            cmd.append("-y")
        else:
            cmd.append("-n")

        cmd.extend(["-loglevel", "error"])

        if self.config.extra_ffmpeg_args:
            cmd.extend(self.config.extra_ffmpeg_args)

        cmd.append(str(output_file))
        return cmd

    def convert_single_file(
        self,
        input_file: Path,
        dest_folder: Path,
        source_root: Optional[Path] = None,
    ) -> FileConversionStatus:
        """
        Convert a single AVI file to MP4 format.

        Args:
            input_file: Source .avi file.
            dest_folder: Root destination folder.
            source_root: Optional base source folder (for preserving relative subfolder trees).
        """
        start_time = time.time()

        # Determine relative subpath if recursive
        if self.config.recursive and source_root:
            try:
                rel_path = input_file.relative_to(source_root)
                target_dir = dest_folder / rel_path.parent
            except ValueError:
                target_dir = dest_folder
        else:
            target_dir = dest_folder

        target_dir.mkdir(parents=True, exist_ok=True)
        output_file = target_dir / (input_file.stem + ".mp4")

        # Check if output exists and overwrite is disabled
        if output_file.exists() and not self.config.overwrite:
            logger.info(f"Skipping (already exists): {output_file.name}")
            return FileConversionStatus(
                input_path=input_file,
                output_path=output_file,
                success=True,
                skipped=True,
                duration_seconds=0.0,
            )

        if self.config.dry_run:
            logger.info(
                f"[DRY RUN] Would convert: {input_file.name} -> {output_file.name}"
            )
            return FileConversionStatus(
                input_path=input_file,
                output_path=output_file,
                success=True,
                skipped=False,
                duration_seconds=0.0,
            )

        cmd = self.build_ffmpeg_command(input_file, output_file)

        try:
            res = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True,
            )
            duration = time.time() - start_time
            logger.info(
                f"Success: {input_file.name} -> {output_file.name} ({duration:.2f}s)"
            )
            return FileConversionStatus(
                input_path=input_file,
                output_path=output_file,
                success=True,
                duration_seconds=duration,
            )
        except subprocess.CalledProcessError as e:
            duration = time.time() - start_time
            err_msg = e.stderr.strip() if e.stderr else f"Exit code {e.returncode}"
            logger.error(f"Failed: {input_file.name} - {err_msg}")
            return FileConversionStatus(
                input_path=input_file,
                output_path=output_file,
                success=False,
                error_message=err_msg,
                duration_seconds=duration,
            )
        except FileNotFoundError:
            duration = time.time() - start_time
            err_msg = f"FFmpeg not found: '{self.config.ffmpeg_path}'"
            logger.error(err_msg)
            return FileConversionStatus(
                input_path=input_file,
                output_path=output_file,
                success=False,
                error_message=err_msg,
                duration_seconds=duration,
            )
        except Exception as e:
            duration = time.time() - start_time
            err_msg = str(e)
            logger.error(f"Unexpected error converting {input_file.name}: {err_msg}")
            return FileConversionStatus(
                input_path=input_file,
                output_path=output_file,
                success=False,
                error_message=err_msg,
                duration_seconds=duration,
            )

    def convert_all(
        self,
        source_folder: str | Path,
        dest_folder: str | Path,
        progress_callback: Optional[
            Callable[[FileConversionStatus, int, int], None]
        ] = None,
    ) -> ConversionResult:
        """
        Convert all discovered AVI files in source_folder to MP4 in dest_folder.

        Args:
            source_folder: Source directory containing AVI files.
            dest_folder: Target directory for MP4 files.
            progress_callback: Optional callback func(status, completed_count, total_count).

        Returns:
            ConversionResult object containing statistics and individual statuses.
        """
        source_path = Path(source_folder)
        dest_path = Path(dest_folder)

        # Check FFmpeg presence first
        ffmpeg_ok, ffmpeg_info = self.check_ffmpeg()
        if not ffmpeg_ok:
            raise FFmpegNotFoundError(ffmpeg_info)

        dest_path.mkdir(parents=True, exist_ok=True)
        avi_files = self.find_files(source_path)

        total_files = len(avi_files)
        if total_files == 0:
            logger.warning(f"No AVI files found in {source_path}")
            return ConversionResult(
                total_files=0,
                successful_files=0,
                failed_files=0,
                skipped_files=0,
                elapsed_time=0.0,
                statuses=[],
            )

        start_time = time.time()
        statuses: list[FileConversionStatus] = []
        completed_count = 0

        if self.config.workers > 1 and total_files > 1 and not self.config.dry_run:
            # Parallel execution
            with concurrent.futures.ThreadPoolExecutor(
                max_workers=self.config.workers
            ) as executor:
                future_to_file = {
                    executor.submit(
                        self.convert_single_file,
                        file_path,
                        dest_path,
                        source_path,
                    ): file_path
                    for file_path in avi_files
                }
                for future in concurrent.futures.as_completed(future_to_file):
                    status = future.result()
                    statuses.append(status)
                    completed_count += 1
                    if progress_callback:
                        progress_callback(status, completed_count, total_files)
        else:
            # Sequential execution
            for file_path in avi_files:
                status = self.convert_single_file(file_path, dest_path, source_path)
                statuses.append(status)
                completed_count += 1
                if progress_callback:
                    progress_callback(status, completed_count, total_files)

        elapsed = time.time() - start_time
        success_count = sum(1 for s in statuses if s.success and not s.skipped)
        skipped_count = sum(1 for s in statuses if s.skipped)
        failed_count = sum(1 for s in statuses if not s.success)

        return ConversionResult(
            total_files=total_files,
            successful_files=success_count,
            failed_files=failed_count,
            skipped_files=skipped_count,
            elapsed_time=elapsed,
            statuses=statuses,
        )


def convert_avi_to_mp4(
    source_folder: str | Path,
    dest_folder: str | Path,
    config: Optional[ConversionConfig] = None,
    **kwargs,
) -> ConversionResult:
    """
    Convenience function to batch convert AVI files to MP4.

    Args:
        source_folder: Path to folder containing .avi files.
        dest_folder: Path to folder where .mp4 files will be saved.
        config: Optional ConversionConfig instance.
        **kwargs: Optional keyword arguments to pass to ConversionConfig if config is not supplied.

    Returns:
        ConversionResult
    """
    if config is None:
        config = ConversionConfig(**kwargs)
    converter = BatchConverter(config=config)
    return converter.convert_all(source_folder, dest_folder)
