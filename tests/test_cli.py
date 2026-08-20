"""
Unit tests for the CLI module.
"""

import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

src_path = Path(__file__).resolve().parent.parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from avi_to_mp4.cli import build_parser, main, progress_reporter, prompt_interactive
from avi_to_mp4.converter import ConversionResult, FileConversionStatus


class TestCLIParser(unittest.TestCase):
    """Test CLI argument parser configuration and options."""

    def setUp(self):
        self.parser = build_parser()

    def test_parser_defaults(self):
        args = self.parser.parse_args(["-s", "C:/test", "-d", "C:/out"])
        self.assertEqual(args.source, "C:/test")
        self.assertEqual(args.dest, "C:/out")
        self.assertFalse(args.recursive)
        self.assertEqual(args.workers, 1)
        self.assertEqual(args.crf, 23)
        self.assertEqual(args.preset, "medium")
        self.assertEqual(args.audio_bitrate, "192k")
        self.assertFalse(args.no_overwrite)
        self.assertFalse(args.dry_run)
        self.assertEqual(args.ffmpeg_path, "ffmpeg")

    def test_parser_custom_options(self):
        args = self.parser.parse_args([
            "-s", "/videos",
            "-d", "/output",
            "-r",
            "-w", "4",
            "-q", "18",
            "-p", "slow",
            "-b", "320k",
            "--no-overwrite",
            "--dry-run",
            "--ffmpeg-path", "/usr/bin/ffmpeg",
            "--verbose",
        ])
        self.assertEqual(args.source, "/videos")
        self.assertEqual(args.dest, "/output")
        self.assertTrue(args.recursive)
        self.assertEqual(args.workers, 4)
        self.assertEqual(args.crf, 18)
        self.assertEqual(args.preset, "slow")
        self.assertEqual(args.audio_bitrate, "320k")
        self.assertTrue(args.no_overwrite)
        self.assertTrue(args.dry_run)
        self.assertEqual(args.ffmpeg_path, "/usr/bin/ffmpeg")
        self.assertTrue(args.verbose)


class TestCLIMain(unittest.TestCase):
    """Test CLI main() execution logic."""

    def setUp(self):
        self.temp_src = tempfile.TemporaryDirectory()
        self.temp_dst = tempfile.TemporaryDirectory()
        self.src_path = Path(self.temp_src.name)
        self.dst_path = Path(self.temp_dst.name)

        (self.src_path / "sample.avi").touch()

    def tearDown(self):
        self.temp_src.cleanup()
        self.temp_dst.cleanup()

    def test_cli_missing_source_non_interactive(self):
        with patch("sys.stdin.isatty", return_value=False):
            with patch("sys.stderr", new_callable=io.StringIO):
                ret = main([])
                self.assertEqual(ret, 2)

    def test_cli_dry_run_success(self):
        with patch("sys.stdout", new_callable=io.StringIO):
            ret = main([
                "-s", str(self.src_path),
                "-d", str(self.dst_path),
                "--dry-run",
            ])
            self.assertEqual(ret, 0)

    def test_cli_invalid_config(self):
        with patch("sys.stderr", new_callable=io.StringIO):
            ret = main([
                "-s", str(self.src_path),
                "-d", str(self.dst_path),
                "-q", "99",
                "--dry-run",
            ])
            self.assertEqual(ret, 2)

    def test_cli_ffmpeg_missing(self):
        with patch("avi_to_mp4.converter.BatchConverter.check_ffmpeg", return_value=(False, "FFmpeg missing")):
            with patch("sys.stderr", new_callable=io.StringIO):
                ret = main([
                    "-s", str(self.src_path),
                    "-d", str(self.dst_path),
                ])
                self.assertEqual(ret, 1)

    def test_cli_conversion_success(self):
        fake_result = ConversionResult(
            total_files=1,
            successful_files=1,
            failed_files=0,
            skipped_files=0,
            elapsed_time=1.5,
            statuses=[
                FileConversionStatus(
                    input_path=self.src_path / "sample.avi",
                    output_path=self.dst_path / "sample.mp4",
                    success=True,
                    duration_seconds=1.5,
                )
            ],
        )

        with patch("avi_to_mp4.converter.BatchConverter.check_ffmpeg", return_value=(True, "FFmpeg 6.0")):
            with patch("avi_to_mp4.converter.BatchConverter.convert_all", return_value=fake_result):
                with patch("sys.stdout", new_callable=io.StringIO):
                    ret = main([
                        "-s", str(self.src_path),
                        "-d", str(self.dst_path),
                    ])
                    self.assertEqual(ret, 0)

    def test_cli_conversion_failures_returns_1(self):
        fake_result = ConversionResult(
            total_files=1,
            successful_files=0,
            failed_files=1,
            skipped_files=0,
            elapsed_time=0.5,
            statuses=[
                FileConversionStatus(
                    input_path=self.src_path / "sample.avi",
                    output_path=self.dst_path / "sample.mp4",
                    success=False,
                    error_message="Encoding error",
                    duration_seconds=0.5,
                )
            ],
        )

        with patch("avi_to_mp4.converter.BatchConverter.check_ffmpeg", return_value=(True, "FFmpeg 6.0")):
            with patch("avi_to_mp4.converter.BatchConverter.convert_all", return_value=fake_result):
                with patch("sys.stdout", new_callable=io.StringIO):
                    ret = main([
                        "-s", str(self.src_path),
                        "-d", str(self.dst_path),
                    ])
                    self.assertEqual(ret, 1)

    def test_progress_reporter(self):
        status_ok = FileConversionStatus(
            input_path=Path("input.avi"),
            output_path=Path("output.mp4"),
            success=True,
            duration_seconds=2.1,
        )
        status_skip = FileConversionStatus(
            input_path=Path("skip.avi"),
            output_path=Path("skip.mp4"),
            success=True,
            skipped=True,
        )
        status_err = FileConversionStatus(
            input_path=Path("fail.avi"),
            output_path=Path("fail.mp4"),
            success=False,
            error_message="Corrupted header",
        )

        with patch("sys.stdout", new_callable=io.StringIO) as fake_out:
            progress_reporter(status_ok, 1, 3)
            progress_reporter(status_skip, 2, 3)
            progress_reporter(status_err, 3, 3)
            output = fake_out.getvalue()
            self.assertIn("SUCCESS", output)
            self.assertIn("SKIPPED", output)
            self.assertIn("FAILED", output)


if __name__ == "__main__":
    unittest.main()
