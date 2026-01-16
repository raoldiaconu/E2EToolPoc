"""Version detection and comparison utilities for Android devices.

This module provides functions to detect app versions from connected Android devices
using adb commands and compare version strings.
"""

import re
import subprocess
import sys
from typing import Any, Dict, Optional


def _check_adb_available() -> bool:
    """Check if adb is available in PATH.
    
    Returns:
        True if adb is available, False otherwise.
    """
    try:
        subprocess.run(
            ["adb", "version"],
            capture_output=True,
            check=True,
            timeout=5,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return False


def _check_device_connected() -> bool:
    """Check if any Android device is connected via adb.
    
    Returns:
        True if at least one device is connected, False otherwise.
    """
    try:
        result = subprocess.run(
            ["adb", "devices"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        # Parse output: should have at least one device line (not just "List of devices")
        lines = result.stdout.strip().split("\n")
        # Filter out empty lines and the header line
        device_lines = [line for line in lines if line.strip() and "List of devices" not in line]
        # Check if any line contains a device (format: "device_id    device")
        return any("device" in line.lower() for line in device_lines)
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return False


def _parse_version_from_adb_output(output: str, package_name: str) -> Optional[str]:
    """Parse version from adb dumpsys package output.
    
    Args:
        output: The output from 'adb shell dumpsys package <package_name>'
        package_name: The package name being queried (for error messages)
    
    Returns:
        Version string (e.g., "25.114.US.4426") if found, None otherwise.
    """
    # Look for versionName in the output
    # Common patterns:
    #   versionName=25.114.US.4426
    #   versionName = 25.114.US.4426
    #   versionName: 25.114.US.4426
    
    patterns = [
        r"versionName\s*=\s*([^\s\n]+)",  # versionName=value or versionName = value
        r"versionName:\s*([^\s\n]+)",     # versionName: value
        r'"versionName"\s*:\s*"([^"]+)"', # JSON-like format
    ]
    
    for pattern in patterns:
        match = re.search(pattern, output, re.IGNORECASE)
        if match:
            version = match.group(1).strip()
            # Remove quotes if present
            version = version.strip('"\'')
            if version:
                return version
    
    return None


def get_app_version_from_device(platform: str, package_name: str) -> Optional[str]:
    """Get app version from device using adb.
    
    Args:
        platform: Platform name ("android" or "ios"). Currently only "android" is supported.
        package_name: Android package name (e.g., "com.mcdonalds.app.qa")
    
    Returns:
        Version string (e.g., "25.114.US.4426") if found, None on parsing error.
    
    Raises:
        SystemExit: If adb is not available, device is not connected, or package is not found.
    """
    if platform.lower() != "android":
        sys.exit(f"Error: Platform '{platform}' is not supported. Only 'android' is currently supported.")
    
    # Check if adb is available
    if not _check_adb_available():
        sys.exit(
            "Error: ADB not found. Please install Android SDK platform-tools.\n"
            "  - Download from: https://developer.android.com/studio/releases/platform-tools\n"
            "  - Or install via: brew install android-platform-tools (macOS)"
        )
    
    # Check if device is connected
    if not _check_device_connected():
        sys.exit(
            "Error: No Android device connected. Please connect a device and try again.\n"
            "  - Check connection: adb devices\n"
            "  - Make sure USB debugging is enabled on your device"
        )
    
    # Get package info using adb
    try:
        result = subprocess.run(
            ["adb", "shell", "dumpsys", "package", package_name],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        
        # Check if package exists (adb returns output even if package doesn't exist)
        if "Unable to find package" in result.stdout or "Package [" + package_name + "] doesn't exist" in result.stdout:
            sys.exit(
                f"Error: Package '{package_name}' not found on device.\n"
                f"  - Make sure the app is installed on the connected device\n"
                f"  - Verify package name: {package_name}"
            )
        
        # Parse version from output
        version = _parse_version_from_adb_output(result.stdout, package_name)
        
        if version is None:
            sys.exit(
                f"Error: Could not parse version from package '{package_name}'.\n"
                f"  - Package may not be installed or may not have version information"
            )
        
        return version
        
    except subprocess.CalledProcessError as e:
        sys.exit(
            f"Error: Failed to query device for package '{package_name}'.\n"
            f"  - ADB command failed: {e}\n"
            f"  - Make sure device is properly connected"
        )
    except subprocess.TimeoutExpired:
        sys.exit(
            f"Error: ADB command timed out while querying package '{package_name}'.\n"
            f"  - Device may be unresponsive. Try disconnecting and reconnecting."
        )


def compare_versions(current: str, previous: Optional[str]) -> Dict[str, Any]:
    """Compare two version strings.
    
    Handles custom version format like "25.114.US.4426" (not semantic versioning).
    Compares by splitting on "." and comparing segments numerically where possible.
    
    Args:
        current: Current version string (e.g., "25.114.US.4426")
        previous: Previous version string, or None for first run
    
    Returns:
        Dictionary with keys:
            - is_new: bool - True if current is newer than previous (or previous is None)
            - is_same: bool - True if versions are identical
            - current: str - Current version string
            - previous: Optional[str] - Previous version string
            - comparison: str - One of "newer", "older", "same", "first_run"
    """
    if previous is None:
        return {
            "is_new": True,
            "is_same": False,
            "current": current,
            "previous": None,
            "comparison": "first_run",
        }
    
    if current == previous:
        return {
            "is_new": False,
            "is_same": True,
            "current": current,
            "previous": previous,
            "comparison": "same",
        }
    
    # Split versions into segments
    current_parts = current.split(".")
    previous_parts = previous.split(".")
    
    # Compare segment by segment
    max_len = max(len(current_parts), len(previous_parts))
    
    for i in range(max_len):
        current_seg = current_parts[i] if i < len(current_parts) else "0"
        previous_seg = previous_parts[i] if i < len(previous_parts) else "0"
        
        # Try to compare as numbers first
        try:
            current_num = int(current_seg)
            previous_num = int(previous_seg)
            
            if current_num > previous_num:
                return {
                    "is_new": True,
                    "is_same": False,
                    "current": current,
                    "previous": previous,
                    "comparison": "newer",
                }
            elif current_num < previous_num:
                return {
                    "is_new": False,
                    "is_same": False,
                    "current": current,
                    "previous": previous,
                    "comparison": "older",
                }
            # If equal, continue to next segment
        except ValueError:
            # If not numeric, compare as strings
            if current_seg > previous_seg:
                return {
                    "is_new": True,
                    "is_same": False,
                    "current": current,
                    "previous": previous,
                    "comparison": "newer",
                }
            elif current_seg < previous_seg:
                return {
                    "is_new": False,
                    "is_same": False,
                    "current": current,
                    "previous": previous,
                    "comparison": "older",
                }
            # If equal, continue to next segment
    
    # If all segments are equal, versions are the same (shouldn't reach here, but handle it)
    return {
        "is_new": False,
        "is_same": True,
        "current": current,
        "previous": previous,
        "comparison": "same",
    }
