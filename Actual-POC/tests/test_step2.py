#!/usr/bin/env python3
"""Test script for Step 2: Version Detection.

This script tests the version detection functionality with a real Android device.
Run this to verify Step 2 works before proceeding to Step 3.
"""

import sys
from pathlib import Path

# Add project root to path so we can import src
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.tools.version_utils import compare_versions, get_app_version_from_device


def test_version_detection():
    """Test version detection from device."""
    print("=" * 60)
    print("Testing Version Detection from Device")
    print("=" * 60)
    
    platform = "android"
    package_name = "com.mcdonalds.app.qa"
    
    print(f"\nPlatform: {platform}")
    print(f"Package: {package_name}")
    print("\nAttempting to detect version from device...")
    print("(This will exit with an error if device is not connected)\n")
    
    try:
        version = get_app_version_from_device(platform, package_name)
        print(f"✅ SUCCESS: Detected version: {version}")
        return version
    except SystemExit as e:
        print(f"❌ ERROR: {e}")
        sys.exit(1)


def test_version_comparison(current_version: str):
    """Test version comparison logic."""
    print("\n" + "=" * 60)
    print("Testing Version Comparison Logic")
    print("=" * 60)
    
    test_cases = [
        (current_version, None, "First run (no previous version)"),
        (current_version, current_version, "Same version"),
        ("26.114.US.4426", current_version, "Newer major version"),
        ("25.115.US.4426", current_version, "Newer minor version"),
        ("25.114.US.4427", current_version, "Newer patch version"),
        ("24.114.US.4426", current_version, "Older major version"),
    ]
    
    print(f"\nCurrent version: {current_version}\n")
    
    for current, previous, description in test_cases:
        result = compare_versions(current, previous)
        status = "✅" if result["is_new"] or result["is_same"] else "ℹ️"
        print(f"{status} {description}:")
        print(f"   Current:  {result['current']}")
        print(f"   Previous: {result['previous'] or 'None'}")
        print(f"   Result:   {result['comparison']} (is_new={result['is_new']}, is_same={result['is_same']})")
        print()


def main():
    """Main test function."""
    print("\n" + "=" * 60)
    print("Step 2: Version Detection - Test Script")
    print("=" * 60)
    print("\nThis script will:")
    print("1. Test version detection from your connected Android device")
    print("2. Test version comparison logic with various scenarios")
    print("\nMake sure:")
    print("- Android device/emulator is connected")
    print("- ADB is available in PATH")
    print("- App 'com.mcdonalds.app.qa' is installed on device")
    print("\nPress Ctrl+C to cancel, or Enter to continue...")
    
    try:
        input()
    except KeyboardInterrupt:
        print("\n\nCancelled.")
        sys.exit(0)
    
    # Test 1: Version Detection
    try:
        current_version = test_version_detection()
    except SystemExit:
        print("\n❌ Version detection failed. Please check:")
        print("   - Device is connected: adb devices")
        print("   - ADB is available: adb version")
        print("   - App is installed on device")
        sys.exit(1)
    
    # Test 2: Version Comparison
    test_version_comparison(current_version)
    
    print("=" * 60)
    print("✅ All Step 2 tests completed successfully!")
    print("=" * 60)
    print("\nYou can now proceed to Step 3: Version History Management")
    print()


if __name__ == "__main__":
    main()
