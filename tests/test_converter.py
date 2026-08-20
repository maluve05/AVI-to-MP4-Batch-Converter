"""
Unit tests for the converter module.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

src_path = Path(__file__).resolve().parent.parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from avi_to_mp4.converter import (
    BatchConverter,
    ConversionConfig,
    ConversionResult,
    FFmpegNotFoundError,
    FileConversionStatus,
    convert_avi_to_mp4,
)


class TestConversionConfig(unittest.TestCase):
    """Test configuration validation and defaults."""

    def test_default_config(self):
        config = ConversionConfig()
        config.validate()
        self.assertEqual(config.video_codec, "libx264")
        self.assertEqual(config.audio_codec, "aac")
        self.assertEqual(config.crf, 23)
        self.assertEqual(config.preset, "medium")
        self.assertEqual(config.audio_bitrate, "192k")
        self.assertTrue(config.overwrite)
        self.assertFalse(config.recursive)
        self.assertEqual(config.workers, 1)
        self.assertFalse(config.dry_run)

    def test_invalid_crf(self):
        config = ConversionConfig(crf=55)
        with self.assertRaises(ValueError) as ctx:
            config.validate()
        self.assertIn("CRF must be between 0 and 51", str(ctx.exception))

        config_neg = ConversionConfig(crf=-1)
        with self.assertRaises(ValueError):
            config_neg.validate()

    def test_invalid_preset(self):
        config = ConversionConfig(preset="ludicrous_speed")
        with self.assertRaises(ValueError) as ctx:
            config.validate()
        self.assertIn("Invalid preset", str(ctx.exception))

    def test_invalid_workers(self):
        config = ConversionConfig(workers=0)
        with self.assertRaises(ValueError) as ctx:
            config.validate()
        self.assertIn("Workers must be at least 1", str(ctx.exception))


class TestBatchConverterFileDiscovery(unittest.TestCase):
    """Test file searching and discovery logic."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.source_path = Path(self.temp_dir.name)

        # Create dummy test files
        (self.source_path / "video1.avi").touch()
        (self.source_path / "video2.AVI").touch()
        (self.source_path / "video3.Avi").touch()
        (self.source_path / "notes.txt").touch()
        (self.source_path / "movie.mp4").touch()

        # Nested folder
        self.sub_dir = self.source_path / "subfolder"
        self.sub_dir.mkdir()
        (self.sub_dir / "nested1.avi").touch()
        (self.sub_dir / "nested2.AVI").touch()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_find_files_flat(self):
        converter = BatchConverter(ConversionConfig(recursive=False))
        files = converter.find_files(self.source_path)
        names = [f.name for f in files]
        self.assertEqual(len(files), 3)
        self.assertIn("video1.avi", names)
        self.assertIn("video2.AVI", names)
        self.assertIn("video3.Avi", names)
        self.assertNotIn("nested1.avi", names)
        self.assertNotIn("notes.txt", names)

    def test_find_files_recursive(self):
        converter = BatchConverter(ConversionConfig(recursive=True))
        files = converter.find_files(self.source_path)
        names = [f.name for f in files]
        self.assertEqual(len(files), 5)
        self.assertIn("nested1.avi", names)
        self.assertIn("nested2.AVI", names)

    def test_find_files_non_existent_folder(self):
        converter = BatchConverter()
        with self.assertRaises(FileNotFoundError):
            converter.find_files(self.source_path / "non_existent_dir_12345")

    def test_find_files_file_not_directory(self):
        converter = BatchConverter()
        file_path = self.source_path / "video1.avi"
        with self.assertRaises(NotADirectoryError):
            converter.find_files(file_path)


class TestFFmpegCommandBuilding(unittest.TestCase):
    """Test FFmpeg command generation."""

    def test_command_structure(self):
        config = ConversionConfig(
            video_codec="libx264",
            audio_codec="aac",
            crf=20,
            preset="fast",
            audio_bitrate="256k",
            overwrite=True,
            extra_ffmpeg_args=["-vf", "scale=1280:720"],
        )
        converter = BatchConverter(config)
        inp = Path("/fake/input.avi")
        out = Path("/fake/output.mp4")
        cmd = converter.build_ffmpeg_command(inp, out)

        self.assertEqual(cmd[0], "ffmpeg")
        self.assertEqual(cmd[1:3], ["-i", str(inp)])
        self.assertEqual(cmd[3:5], ["-c:v", "libx264"])
        self.assertIn("-crf", cmd)
        self.assertEqual(cmd[cmd.index("-crf") + 1], "20")
        self.assertIn("-preset", cmd)
        self.assertEqual(cmd[cmd.index("-preset") + 1], "fast")
        self.assertIn("-b:a", cmd)
        self.assertEqual(cmd[cmd.index("-b:a") + 1], "256k")
        self.assertIn("-y", cmd)
        self.assertIn("-vf", cmd)
        self.assertEqual(cmd[-1], str(out))

    def test_command_no_overwrite(self):
        config = ConversionConfig(overwrite=False)
        converter = BatchConverter(config)
        cmd = converter.build_ffmpeg_command(Path("in.avi"), Path("out.mp4"))
        self.assertIn("-n", cmd)
        self.assertNotIn("-y", cmd)


class TestConversionExecution(unittest.TestCase):
    """Test single file and batch conversion runs with mocks."""

    def setUp(self):
        self.temp_src = tempfile.TemporaryDirectory()
        self.temp_dst = tempfile.TemporaryDirectory()
        self.src_path = Path(self.temp_src.name)
        self.dst_path = Path(self.temp_dst.name)

        (self.src_path / "clip1.avi").touch()
        (self.src_path / "clip2.avi").touch()

    def tearDown(self):
        self.temp_src.cleanup()
        self.temp_dst.cleanup()

    def test_dry_run_mode(self):
        config = ConversionConfig(dry_run=True)
        converter = BatchConverter(config)
        res = converter.convert_all(self.src_path, self.dst_path)

        self.assertEqual(res.total_files, 2)
        self.assertEqual(res.successful_files, 2)
        self.assertEqual(res.failed_files, 0)
        self.assertTrue(res.is_all_successful)

    def test_skip_existing_file(self):
        config = ConversionConfig(overwrite=False, dry_run=False)
        converter = BatchConverter(config)

        # Pre-create output file
        (self.dst_path / "clip1.mp4").touch()

        with patch.object(converter, "check_ffmpeg", return_value=(True, "FFmpeg 6.0")):
            with patch("subprocess.run") as mock_run:
                mock_run.return_value = subprocess.CompletedProcess(args=[], returncode=0, stdout="", stderr="")
                res = converter.convert_all(self.src_path, self.dst_path)

                self.assertEqual(res.skipped_files, 1)
                self.assertEqual(res.successful_files, 1)
                self.assertEqual(mock_run.call_count, 1)

    def test_successful_batch_conversion(self):
        config = ConversionConfig(dry_run=False)
        converter = BatchConverter(config)

        with patch.object(converter, "check_ffmpeg", return_value=(True, "FFmpeg 6.0")):
            with patch("subprocess.run") as mock_run:
                mock_run.return_value = subprocess.CompletedProcess(args=[], returncode=0, stdout="", stderr="")
                res = converter.convert_all(self.src_path, self.dst_path)

                self.assertEqual(res.total_files, 2)
                self.assertEqual(res.successful_files, 2)
                self.assertEqual(res.failed_files, 0)
                self.assertEqual(mock_run.call_count, 2)
                self.assertTrue(res.is_all_successful)
                self.assertIn("CONVERSION SUMMARY", res.summary())

    def test_parallel_conversion(self):
        config = ConversionConfig(workers=2, dry_run=False)
        converter = BatchConverter(config)

        with patch.object(converter, "check_ffmpeg", return_value=(True, "FFmpeg 6.0")):
            with patch("subprocess.run") as mock_run:
                mock_run.return_value = subprocess.CompletedProcess(args=[], returncode=0, stdout="", stderr="")
                
                callback_counts = []
                def callback(status, completed, total):
                    callback_counts.append((completed, total))

                res = converter.convert_all(self.src_path, self.dst_path, progress_callback=callback)

                self.assertEqual(res.total_files, 2)
                self.assertEqual(res.successful_files, 2)
                self.assertEqual(len(callback_counts), 2)

    def test_failed_subprocess_conversion(self):
        config = ConversionConfig(dry_run=False)
        converter = BatchConverter(config)

        with patch.object(converter, "check_ffmpeg", return_value=(True, "FFmpeg 6.0")):
            with patch("subprocess.run") as mock_run:
                mock_run.side_effect = subprocess.CalledProcessError(
                    returncode=1,
                    cmd=["ffmpeg"],
                    stderr="Invalid data found when processing input",
                )
                res = converter.convert_all(self.src_path, self.dst_path)

                self.assertEqual(res.total_files, 2)
                self.assertEqual(res.failed_files, 2)
                self.assertEqual(res.successful_files, 0)
                self.assertFalse(res.is_all_successful)
                self.assertIn("Invalid data found", res.statuses[0].error_message)

    def test_missing_ffmpeg_raises(self):
        config = ConversionConfig(ffmpeg_path="nonexistent_ffmpeg_bin_12345", dry_run=False)
        converter = BatchConverter(config)

        with self.assertRaises(FFmpegNotFoundError):
            converter.convert_all(self.src_path, self.dst_path)

    def test_convert_avi_to_mp4_helper(self):
        with patch("avi_to_mp4.converter.BatchConverter.convert_all") as mock_convert:
            mock_convert.return_value = ConversionResult(
                total_files=0, successful_files=0, failed_files=0, skipped_files=0, elapsed_time=0.0
            )
            res = convert_avi_to_mp4(self.src_path, self.dst_path, crf=28)
            self.assertEqual(res.total_files, 0)
            mock_convert.assert_called_once_with(self.src_path, self.dst_path)


if __name__ == "__main__":
    unittest.main()
