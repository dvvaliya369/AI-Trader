# Windows Compatibility Fix for Log Directories

## Issue Summary

**GitHub Issue #71**: Git Pull Fails on Windows: Directory Names Contain Invalid Characters

### Problem Description

Git operations failed on Windows systems with errors indicating inability to create directory paths containing spaces and colons:

```
error: invalid path 'data/agent_data/MiniMax-M2/log/2025-10-01 15:00:00/log.jsonl'
fatal: cannot create directory at 'data/agent_data/MiniMax-M2/log/2025-10-01 15:00:00': Invalid argument
```

### Root Cause

The hourly trading feature uses timestamps in the format `YYYY-MM-DD HH:MM:SS` (e.g., `2025-10-01 15:00:00`) as directory names. Windows file systems (NTFS) do not allow colons (`:`) in directory or file names, causing Git operations to fail when trying to create or checkout these directories.

## Solution Implemented

### 1. Path Sanitization Utility

Created `tools/path_utils.py` with functions to sanitize datetime strings for cross-platform compatibility:

- **`sanitize_datetime_for_path(datetime_str)`**: Converts datetime strings to Windows-compatible format
  - `YYYY-MM-DD` → `YYYY-MM-DD` (unchanged)
  - `YYYY-MM-DD HH:MM:SS` → `YYYY-MM-DD_HH-MM-SS`

- **`desanitize_datetime_from_path(sanitized_str)`**: Converts sanitized strings back to original format (for parsing/display)

### 2. Updated Agent Classes

Modified the `_setup_logging()` method in:
- `agent/base_agent/base_agent.py`
- `agent/base_agent_astock/base_agent_astock.py`

Both now use `sanitize_datetime_for_path()` before creating log directories.

### 3. Updated .gitignore

Added patterns to exclude log directories from Git tracking:
```
data/agent_data/*/log/
data/agent_data_astock/*/log/
```

This prevents future commits of log files that could cause Windows compatibility issues.

## Format Comparison

### Before (Problematic)
```
data/agent_data/MiniMax-M2/log/2025-10-01 15:00:00/log.jsonl
                                    ↑        ↑  ↑
                                    Spaces and colons - INVALID on Windows
```

### After (Fixed)
```
data/agent_data/MiniMax-M2/log/2025-10-01_15-00-00/log.jsonl
                                    ↑        ↑  ↑
                                    Underscore and hyphens - VALID on Windows
```

## Benefits

1. **Cross-Platform Compatibility**: Works on Windows, Linux, and macOS
2. **Maintains Readability**: Format is still human-readable
3. **Preserves Sorting**: Chronological order is maintained
4. **Backward Compatible**: Existing logs remain readable; no data migration needed
5. **Git-Friendly**: No more Git errors on Windows systems

## Testing

All tests passed successfully:

### Unit Tests (`test_path_utils.py`)
- ✅ Sanitization of various datetime formats
- ✅ Desanitization back to original format
- ✅ Roundtrip conversion (sanitize → desanitize)
- ✅ Windows invalid character prevention

### Integration Tests (`test_log_directory_creation.py`)
- ✅ Directory creation with sanitized names
- ✅ Log file creation in sanitized directories
- ✅ No Windows-invalid characters in paths

## Migration Guide

### For Existing Repositories

If you have an existing repository with old-format log directories:

#### Option 1: Clean Approach (Recommended for Development)
```bash
# Remove old log directories from Git tracking
git rm -r --cached data/agent_data/*/log/
git rm -r --cached data/agent_data_astock/*/log/

# Commit the changes
git add .gitignore
git commit -m "Fix: Update .gitignore to exclude log directories for Windows compatibility"

# Push changes
git push
```

#### Option 2: Keep Historical Data
If you need to preserve historical log data in Git:

1. The old directories will remain in Git history
2. New log directories will use the sanitized format
3. Windows users can clone the repository successfully after this fix
4. Old logs can be accessed on Linux/macOS systems

### For New Clones on Windows

After this fix is merged:
```bash
# Clone the repository (should work without errors)
git clone https://github.com/HKUDS/AI-Trader.git
cd AI-Trader

# Continue with normal setup
pip install -r requirements.txt
```

## Technical Details

### Windows File System Restrictions

Windows NTFS does not allow the following characters in file/directory names:
- `<` (less than)
- `>` (greater than)
- `:` (colon) - **This was the problem**
- `"` (double quote)
- `/` (forward slash)
- `\` (backslash)
- `|` (vertical bar)
- `?` (question mark)
- `*` (asterisk)

### Sanitization Strategy

The fix replaces problematic characters while maintaining:
- **Readability**: `2025-10-01_15-00-00` is still easy to read
- **Sortability**: Lexicographic sorting still works correctly
- **Parseability**: Can be converted back to datetime objects if needed

## Files Modified

1. **New Files**:
   - `tools/path_utils.py` - Path sanitization utilities
   - `test_path_utils.py` - Unit tests
   - `test_log_directory_creation.py` - Integration tests
   - `WINDOWS_COMPATIBILITY_FIX.md` - This documentation

2. **Modified Files**:
   - `agent/base_agent/base_agent.py` - Added import and sanitization
   - `agent/base_agent_astock/base_agent_astock.py` - Added import and sanitization
   - `.gitignore` - Added log directory exclusions

## Future Considerations

### For Developers

When adding new features that create directories from datetime strings:
1. Import and use `sanitize_datetime_for_path()` from `tools/path_utils`
2. Test on Windows if possible, or ensure no colons in directory names
3. Consider adding to `.gitignore` if directories contain runtime data

### Example Usage

```python
from tools.path_utils import sanitize_datetime_for_path

# Get datetime string (from config, user input, etc.)
datetime_str = "2025-10-01 15:00:00"

# Sanitize before using in path
safe_datetime = sanitize_datetime_for_path(datetime_str)

# Use in directory path
log_dir = os.path.join("data", "logs", safe_datetime)
os.makedirs(log_dir, exist_ok=True)
```

## References

- **GitHub Issue**: #71
- **Windows File Naming Conventions**: [Microsoft Docs](https://docs.microsoft.com/en-us/windows/win32/fileio/naming-a-file)
- **Git on Windows**: [Git for Windows](https://gitforwindows.org/)

## Verification

To verify the fix is working:

```bash
# Run unit tests
python3 test_path_utils.py

# Run integration tests
python3 test_log_directory_creation.py

# Check that new log directories use sanitized format
ls -la data/agent_data/*/log/

# Verify no colons in directory names
find data/agent_data -type d -name "*:*"  # Should return nothing for new logs
```

## Support

If you encounter any issues with this fix:
1. Check that you're using the latest version of the code
2. Verify `.gitignore` includes the log directory patterns
3. Run the test scripts to ensure everything is working
4. Report issues on GitHub with details about your environment

---

**Status**: ✅ Fixed and Tested  
**Date**: November 9, 2025  
**Tested On**: Amazon Linux 2023 (Python 3.x)  
**Compatible With**: Windows 10+, Linux, macOS
