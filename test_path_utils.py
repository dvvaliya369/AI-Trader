#!/usr/bin/env python3
"""
Test script for path_utils.py sanitization functions
"""

import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from tools.path_utils import sanitize_datetime_for_path, desanitize_datetime_from_path


def test_sanitize_datetime_for_path():
    """Test the sanitize_datetime_for_path function"""
    print("=" * 60)
    print("Testing sanitize_datetime_for_path()")
    print("=" * 60)
    
    test_cases = [
        # (input, expected_output, description)
        ("2025-10-01", "2025-10-01", "Daily format (no change)"),
        ("2025-10-01 15:00:00", "2025-10-01_15-00-00", "Hourly format with colons"),
        ("2025-10-01 09:30:45", "2025-10-01_09-30-45", "Hourly format with different time"),
        ("2024-01-01 00:00:00", "2024-01-01_00-00-00", "Midnight time"),
        ("2024-12-31 23:59:59", "2024-12-31_23-59-59", "End of day time"),
        ("", "", "Empty string"),
    ]
    
    all_passed = True
    for input_str, expected, description in test_cases:
        result = sanitize_datetime_for_path(input_str)
        passed = result == expected
        all_passed = all_passed and passed
        
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"\n{status}: {description}")
        print(f"  Input:    '{input_str}'")
        print(f"  Expected: '{expected}'")
        print(f"  Got:      '{result}'")
    
    return all_passed


def test_desanitize_datetime_from_path():
    """Test the desanitize_datetime_from_path function"""
    print("\n" + "=" * 60)
    print("Testing desanitize_datetime_from_path()")
    print("=" * 60)
    
    test_cases = [
        # (input, expected_output, description)
        ("2025-10-01", "2025-10-01", "Daily format (no change)"),
        ("2025-10-01_15-00-00", "2025-10-01 15:00:00", "Sanitized hourly format"),
        ("2025-10-01_09-30-45", "2025-10-01 09:30:45", "Sanitized hourly format with different time"),
        ("2024-01-01_00-00-00", "2024-01-01 00:00:00", "Sanitized midnight time"),
        ("2024-12-31_23-59-59", "2024-12-31 23:59:59", "Sanitized end of day time"),
        ("", "", "Empty string"),
    ]
    
    all_passed = True
    for input_str, expected, description in test_cases:
        result = desanitize_datetime_from_path(input_str)
        passed = result == expected
        all_passed = all_passed and passed
        
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"\n{status}: {description}")
        print(f"  Input:    '{input_str}'")
        print(f"  Expected: '{expected}'")
        print(f"  Got:      '{result}'")
    
    return all_passed


def test_roundtrip():
    """Test that sanitize -> desanitize returns original value"""
    print("\n" + "=" * 60)
    print("Testing Roundtrip (sanitize -> desanitize)")
    print("=" * 60)
    
    test_cases = [
        "2025-10-01",
        "2025-10-01 15:00:00",
        "2024-01-01 00:00:00",
        "2024-12-31 23:59:59",
    ]
    
    all_passed = True
    for original in test_cases:
        sanitized = sanitize_datetime_for_path(original)
        desanitized = desanitize_datetime_from_path(sanitized)
        passed = desanitized == original
        all_passed = all_passed and passed
        
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"\n{status}: Roundtrip test")
        print(f"  Original:     '{original}'")
        print(f"  Sanitized:    '{sanitized}'")
        print(f"  Desanitized:  '{desanitized}'")
    
    return all_passed


def test_windows_compatibility():
    """Test that sanitized paths don't contain Windows-invalid characters"""
    print("\n" + "=" * 60)
    print("Testing Windows Path Compatibility")
    print("=" * 60)
    
    # Windows invalid characters: < > : " / \ | ? *
    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    
    test_cases = [
        "2025-10-01 15:00:00",
        "2024-01-01 00:00:00",
        "2024-12-31 23:59:59",
    ]
    
    all_passed = True
    for datetime_str in test_cases:
        sanitized = sanitize_datetime_for_path(datetime_str)
        
        # Check for invalid characters (excluding the initial date hyphens)
        has_invalid = any(char in sanitized for char in invalid_chars)
        passed = not has_invalid
        all_passed = all_passed and passed
        
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"\n{status}: Windows compatibility check")
        print(f"  Input:     '{datetime_str}'")
        print(f"  Sanitized: '{sanitized}'")
        if has_invalid:
            found_chars = [char for char in invalid_chars if char in sanitized]
            print(f"  ❌ Found invalid characters: {found_chars}")
        else:
            print(f"  ✅ No Windows-invalid characters found")
    
    return all_passed


def main():
    """Run all tests"""
    print("\n" + "🧪" * 30)
    print("PATH UTILS TEST SUITE")
    print("🧪" * 30 + "\n")
    
    results = []
    
    results.append(("sanitize_datetime_for_path", test_sanitize_datetime_for_path()))
    results.append(("desanitize_datetime_from_path", test_desanitize_datetime_from_path()))
    results.append(("roundtrip", test_roundtrip()))
    results.append(("windows_compatibility", test_windows_compatibility()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status}: {test_name}")
        all_passed = all_passed and passed
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 ALL TESTS PASSED! 🎉")
        print("=" * 60)
        return 0
    else:
        print("❌ SOME TESTS FAILED ❌")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
