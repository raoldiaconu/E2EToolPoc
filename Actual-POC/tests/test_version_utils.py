"""Unit tests for version_utils module."""

import subprocess
import sys
from unittest.mock import MagicMock, patch

import pytest

from src.tools.version_utils import (
    _check_adb_available,
    _check_device_connected,
    _parse_version_from_adb_output,
    compare_versions,
    get_app_version_from_device,
)


class TestCheckAdbAvailable:
    """Tests for _check_adb_available function."""

    @patch("src.tools.version_utils.subprocess.run")
    def test_check_adb_available_success(self, mock_run):
        """Test that adb is detected when available."""
        mock_run.return_value = MagicMock()
        assert _check_adb_available() is True
        mock_run.assert_called_once_with(
            ["adb", "version"],
            capture_output=True,
            check=True,
            timeout=5,
        )

    @patch("src.tools.version_utils.subprocess.run")
    def test_check_adb_available_not_found(self, mock_run):
        """Test that adb is not detected when not in PATH."""
        mock_run.side_effect = FileNotFoundError()
        assert _check_adb_available() is False

    @patch("src.tools.version_utils.subprocess.run")
    def test_check_adb_available_process_error(self, mock_run):
        """Test that adb check fails on process error."""
        mock_run.side_effect = subprocess.CalledProcessError(1, "adb")
        assert _check_adb_available() is False


class TestCheckDeviceConnected:
    """Tests for _check_device_connected function."""

    @patch("src.tools.version_utils.subprocess.run")
    def test_check_device_connected_success(self, mock_run):
        """Test that device is detected when connected."""
        mock_run.return_value = MagicMock(
            stdout="List of devices attached\nemulator-5554    device\n"
        )
        assert _check_device_connected() is True

    @patch("src.tools.version_utils.subprocess.run")
    def test_check_device_connected_no_device(self, mock_run):
        """Test that no device is detected when none connected."""
        mock_run.return_value = MagicMock(stdout="List of devices attached\n\n")
        assert _check_device_connected() is False

    @patch("src.tools.version_utils.subprocess.run")
    def test_check_device_connected_not_found(self, mock_run):
        """Test that device check fails when adb not found."""
        mock_run.side_effect = FileNotFoundError()
        assert _check_device_connected() is False


class TestParseVersionFromAdbOutput:
    """Tests for _parse_version_from_adb_output function."""

    def test_parse_version_standard_format(self):
        """Test parsing version with standard format."""
        output = "versionName=25.114.US.4426\nother info"
        result = _parse_version_from_adb_output(output, "com.mcdonalds.app.qa")
        assert result == "25.114.US.4426"

    def test_parse_version_with_spaces(self):
        """Test parsing version with spaces around equals."""
        output = "versionName = 25.114.US.4426\nother info"
        result = _parse_version_from_adb_output(output, "com.mcdonalds.app.qa")
        assert result == "25.114.US.4426"

    def test_parse_version_colon_format(self):
        """Test parsing version with colon separator."""
        output = "versionName: 25.114.US.4426\nother info"
        result = _parse_version_from_adb_output(output, "com.mcdonalds.app.qa")
        assert result == "25.114.US.4426"

    def test_parse_version_json_format(self):
        """Test parsing version from JSON-like format."""
        output = '"versionName": "25.114.US.4426"'
        result = _parse_version_from_adb_output(output, "com.mcdonalds.app.qa")
        assert result == "25.114.US.4426"

    def test_parse_version_not_found(self):
        """Test parsing when version not in output."""
        output = "Package info without versionName"
        result = _parse_version_from_adb_output(output, "com.mcdonalds.app.qa")
        assert result is None

    def test_parse_version_case_insensitive(self):
        """Test parsing is case insensitive."""
        output = "VERSIONNAME=25.114.US.4426"
        result = _parse_version_from_adb_output(output, "com.mcdonalds.app.qa")
        assert result == "25.114.US.4426"


class TestGetAppVersionFromDevice:
    """Tests for get_app_version_from_device function."""

    @patch("src.tools.version_utils._check_device_connected")
    @patch("src.tools.version_utils._check_adb_available")
    @patch("src.tools.version_utils.subprocess.run")
    def test_get_app_version_success(
        self, mock_run, mock_check_adb, mock_check_device
    ):
        """Test successful version detection."""
        mock_check_adb.return_value = True
        mock_check_device.return_value = True
        mock_run.return_value = MagicMock(
            stdout="versionName=25.114.US.4426\nother package info"
        )

        result = get_app_version_from_device("android", "com.mcdonalds.app.qa")
        assert result == "25.114.US.4426"

    @patch("src.tools.version_utils._check_adb_available")
    def test_get_app_version_adb_not_available(self, mock_check_adb):
        """Test error when adb is not available."""
        mock_check_adb.return_value = False

        with pytest.raises(SystemExit) as exc_info:
            get_app_version_from_device("android", "com.mcdonalds.app.qa")
        assert exc_info.value.code == 1
        assert "ADB not found" in str(exc_info.value)

    @patch("src.tools.version_utils._check_device_connected")
    @patch("src.tools.version_utils._check_adb_available")
    def test_get_app_version_device_not_connected(
        self, mock_check_adb, mock_check_device
    ):
        """Test error when device is not connected."""
        mock_check_adb.return_value = True
        mock_check_device.return_value = False

        with pytest.raises(SystemExit) as exc_info:
            get_app_version_from_device("android", "com.mcdonalds.app.qa")
        assert exc_info.value.code == 1
        assert "No Android device connected" in str(exc_info.value)

    @patch("src.tools.version_utils._check_device_connected")
    @patch("src.tools.version_utils._check_adb_available")
    def test_get_app_version_unsupported_platform(self, mock_check_adb, mock_check_device):
        """Test error for unsupported platform."""
        mock_check_adb.return_value = True
        mock_check_device.return_value = True

        with pytest.raises(SystemExit) as exc_info:
            get_app_version_from_device("ios", "com.mcdonalds.app.qa")
        assert exc_info.value.code == 1
        assert "not supported" in str(exc_info.value).lower()

    @patch("src.tools.version_utils._check_device_connected")
    @patch("src.tools.version_utils._check_adb_available")
    @patch("src.tools.version_utils.subprocess.run")
    def test_get_app_version_package_not_found(
        self, mock_run, mock_check_adb, mock_check_device
    ):
        """Test error when package is not found."""
        mock_check_adb.return_value = True
        mock_check_device.return_value = True
        mock_run.return_value = MagicMock(
            stdout="Unable to find package com.mcdonalds.app.qa"
        )

        with pytest.raises(SystemExit) as exc_info:
            get_app_version_from_device("android", "com.mcdonalds.app.qa")
        assert exc_info.value.code == 1
        assert "not found on device" in str(exc_info.value).lower()

    @patch("src.tools.version_utils._check_device_connected")
    @patch("src.tools.version_utils._check_adb_available")
    @patch("src.tools.version_utils.subprocess.run")
    def test_get_app_version_parse_error(
        self, mock_run, mock_check_adb, mock_check_device
    ):
        """Test error when version cannot be parsed."""
        mock_check_adb.return_value = True
        mock_check_device.return_value = True
        mock_run.return_value = MagicMock(stdout="Package info without versionName")

        with pytest.raises(SystemExit) as exc_info:
            get_app_version_from_device("android", "com.mcdonalds.app.qa")
        assert exc_info.value.code == 1
        assert "Could not parse version" in str(exc_info.value)

    @patch("src.tools.version_utils._check_device_connected")
    @patch("src.tools.version_utils._check_adb_available")
    @patch("src.tools.version_utils.subprocess.run")
    def test_get_app_version_timeout(self, mock_run, mock_check_adb, mock_check_device):
        """Test error when adb command times out."""
        mock_check_adb.return_value = True
        mock_check_device.return_value = True
        mock_run.side_effect = subprocess.TimeoutExpired("adb", 10)

        with pytest.raises(SystemExit) as exc_info:
            get_app_version_from_device("android", "com.mcdonalds.app.qa")
        assert exc_info.value.code == 1
        assert "timed out" in str(exc_info.value).lower()


class TestCompareVersions:
    """Tests for compare_versions function."""

    def test_compare_versions_first_run(self):
        """Test comparison when previous is None (first run)."""
        result = compare_versions("25.114.US.4426", None)
        assert result["is_new"] is True
        assert result["is_same"] is False
        assert result["current"] == "25.114.US.4426"
        assert result["previous"] is None
        assert result["comparison"] == "first_run"

    def test_compare_versions_same(self):
        """Test comparison when versions are identical."""
        result = compare_versions("25.114.US.4426", "25.114.US.4426")
        assert result["is_new"] is False
        assert result["is_same"] is True
        assert result["comparison"] == "same"

    def test_compare_versions_newer_major(self):
        """Test comparison when current is newer (major version)."""
        result = compare_versions("26.114.US.4426", "25.114.US.4426")
        assert result["is_new"] is True
        assert result["is_same"] is False
        assert result["comparison"] == "newer"

    def test_compare_versions_newer_minor(self):
        """Test comparison when current is newer (minor version)."""
        result = compare_versions("25.115.US.4426", "25.114.US.4426")
        assert result["is_new"] is True
        assert result["is_same"] is False
        assert result["comparison"] == "newer"

    def test_compare_versions_newer_patch(self):
        """Test comparison when current is newer (patch version)."""
        result = compare_versions("25.114.US.4427", "25.114.US.4426")
        assert result["is_new"] is True
        assert result["is_same"] is False
        assert result["comparison"] == "newer"

    def test_compare_versions_older_major(self):
        """Test comparison when current is older (major version)."""
        result = compare_versions("24.114.US.4426", "25.114.US.4426")
        assert result["is_new"] is False
        assert result["is_same"] is False
        assert result["comparison"] == "older"

    def test_compare_versions_older_minor(self):
        """Test comparison when current is older (minor version)."""
        result = compare_versions("25.113.US.4426", "25.114.US.4426")
        assert result["is_new"] is False
        assert result["is_same"] is False
        assert result["comparison"] == "older"

    def test_compare_versions_string_segment(self):
        """Test comparison with string segments (US vs other)."""
        result = compare_versions("25.114.US.4426", "25.114.CA.4426")
        # US > CA alphabetically, so newer
        assert result["is_new"] is True
        assert result["comparison"] == "newer"

    def test_compare_versions_different_length(self):
        """Test comparison with versions of different lengths."""
        result = compare_versions("25.114.US.4426.1", "25.114.US.4426")
        assert result["is_new"] is True
        assert result["comparison"] == "newer"

    def test_compare_versions_shorter_version(self):
        """Test comparison when current is shorter."""
        result = compare_versions("25.114.US", "25.114.US.4426")
        # Shorter version treated as having "0" for missing segments
        assert result["is_new"] is False
        assert result["comparison"] == "older"
