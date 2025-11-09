#!/usr/bin/env python3
"""
Integration test to verify log directory creation with sanitized datetime strings
"""

import os
import sys
import tempfile
import shutil

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from tools.path_utils import sanitize_datetime_for_path


def test_log_directory_creation():
    """Test that log directories can be created with sanitized datetime strings"""
    print("=" * 60)
    print("Testing Log Directory Creation")
    print("=" * 60)
    
    # Create a temporary directory for testing
    temp_dir = tempfile.mkdtemp(prefix="ai_trader_test_")
    print(f"\n📁 Created temporary test directory: {temp_dir}")
    
    try:
        test_cases = [
            ("2025-10-01", "Daily format"),
            ("2025-10-01 15:00:00", "Hourly format with colons"),
            ("2024-01-01 00:00:00", "Midnight time"),
            ("2024-12-31 23:59:59", "End of day time"),
        ]
        
        all_passed = True
        created_dirs = []
        
        for datetime_str, description in test_cases:
            print(f"\n{'─' * 60}")
            print(f"Test: {description}")
            print(f"Input datetime: '{datetime_str}'")
            
            # Sanitize the datetime string
            sanitized = sanitize_datetime_for_path(datetime_str)
            print(f"Sanitized: '{sanitized}'")
            
            # Simulate the log path structure used in BaseAgent
            signature = "test-agent"
            log_path = os.path.join(temp_dir, signature, "log", sanitized)
            
            try:
                # Try to create the directory
                os.makedirs(log_path, exist_ok=True)
                
                # Verify it was created
                if os.path.exists(log_path) and os.path.isdir(log_path):
                    print(f"✅ PASS: Directory created successfully")
                    print(f"   Path: {log_path}")
                    created_dirs.append(log_path)
                    
                    # Try to create a log file in it
                    log_file = os.path.join(log_path, "log.jsonl")
                    with open(log_file, 'w') as f:
                        f.write('{"test": "data"}\n')
                    
                    if os.path.exists(log_file):
                        print(f"✅ PASS: Log file created successfully")
                        print(f"   File: {log_file}")
                    else:
                        print(f"❌ FAIL: Could not create log file")
                        all_passed = False
                else:
                    print(f"❌ FAIL: Directory was not created")
                    all_passed = False
                    
            except Exception as e:
                print(f"❌ FAIL: Exception occurred: {e}")
                all_passed = False
        
        # Summary
        print(f"\n{'=' * 60}")
        print("DIRECTORY CREATION SUMMARY")
        print(f"{'=' * 60}")
        print(f"Total directories created: {len(created_dirs)}")
        for dir_path in created_dirs:
            print(f"  ✅ {dir_path}")
        
        return all_passed
        
    finally:
        # Clean up temporary directory
        print(f"\n🧹 Cleaning up temporary directory: {temp_dir}")
        shutil.rmtree(temp_dir, ignore_errors=True)


def test_windows_invalid_characters():
    """Verify that no Windows-invalid characters are in the sanitized paths"""
    print("\n" + "=" * 60)
    print("Testing Windows Invalid Character Prevention")
    print("=" * 60)
    
    # Windows invalid characters: < > : " / \ | ? *
    # Note: / and \ are path separators, so we exclude them from this test
    invalid_chars = ['<', '>', ':', '"', '|', '?', '*']
    
    test_datetimes = [
        "2025-10-01 15:00:00",
        "2024-01-01 00:00:00",
        "2024-12-31 23:59:59",
    ]
    
    all_passed = True
    for datetime_str in test_datetimes:
        sanitized = sanitize_datetime_for_path(datetime_str)
        
        # Check each invalid character
        found_invalid = []
        for char in invalid_chars:
            if char in sanitized:
                found_invalid.append(char)
        
        if found_invalid:
            print(f"\n❌ FAIL: Found invalid characters in '{sanitized}'")
            print(f"   Invalid characters: {found_invalid}")
            all_passed = False
        else:
            print(f"\n✅ PASS: No invalid characters in '{sanitized}'")
    
    return all_passed


def main():
    """Run all integration tests"""
    print("\n" + "🧪" * 30)
    print("LOG DIRECTORY CREATION INTEGRATION TEST")
    print("🧪" * 30 + "\n")
    
    results = []
    
    results.append(("log_directory_creation", test_log_directory_creation()))
    results.append(("windows_invalid_characters", test_windows_invalid_characters()))
    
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
        print("🎉 ALL INTEGRATION TESTS PASSED! 🎉")
        print("=" * 60)
        print("\n✅ The fix is working correctly!")
        print("✅ Log directories will be created with Windows-compatible names")
        print("✅ Git operations should work on Windows systems")
        return 0
    else:
        print("❌ SOME INTEGRATION TESTS FAILED ❌")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
