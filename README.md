# Mac Cleaning Tool

A powerful Python-based utility to scan your Mac for unnecessary files and free up disk space safely.

## Features

- **Comprehensive Scanning**: Scans common locations for cache files, logs, and temporary data
- **Application Cache Detection**: Identifies caches from Chrome, Firefox, Safari, Slack, VS Code, Spotify, and more
- **Large File Finder**: Locates large files that may be taking up unnecessary space
- **Developer Tools Cleanup**: Finds Xcode derived data, npm/yarn caches, Homebrew caches, iOS backups
- **Safe Deletion**: Interactive mode with user confirmation before deleting anything
- **Detailed Reports**: Human-readable reports with file sizes and ages
- **JSON Export**: Export scan results to JSON for further analysis
- **Age Filtering**: Only show files older than a specified number of days

## What It Scans

### System Locations
- User caches (`~/Library/Caches`)
- User logs (`~/Library/Logs`)
- Downloads folder
- Trash
- Temporary files

### Developer Tools
- Xcode DerivedData
- iOS device backups
- Homebrew cache
- npm cache (`~/.npm`)
- yarn cache (`~/.yarn/cache`)
- pip cache
- Docker containers (if applicable)

### Application Caches
- Google Chrome
- Firefox
- Safari
- Slack
- Visual Studio Code
- Spotify

### Large Files
- Scans Documents, Downloads, Desktop, Movies, and Music folders
- Configurable size threshold (default: 100MB)

## Installation

This tool requires Python 3.6 or higher. No external dependencies needed - it uses only Python standard library.

```bash
# Clone or download this repository
git clone <repository-url>
cd learning

# Make the script executable
chmod +x mac_cleaner.py
```

## Usage

### Basic Scan

Perform a basic scan to see what can be cleaned:

```bash
python3 mac_cleaner.py --scan
```

### Scan with Custom Parameters

```bash
# Only show cache files older than 60 days
python3 mac_cleaner.py --scan --min-age 60

# Find files larger than 500MB
python3 mac_cleaner.py --scan --large-files 500

# Verbose output to see all files found
python3 mac_cleaner.py --scan -v
```

### Save Report

```bash
# Save report to text file
python3 mac_cleaner.py --scan --report cleaning_report.txt

# Export to JSON for analysis
python3 mac_cleaner.py --scan --json scan_results.json
```

### Interactive Cleaning

**⚠️ WARNING: This will permanently delete files. Use with caution!**

```bash
# Scan and then interactively clean
python3 mac_cleaner.py --scan --clean
```

The interactive mode will:
1. Show each category of files found
2. Display the total size and number of items
3. Ask for confirmation before deleting anything
4. Allow you to view details of what will be deleted
5. Provide a summary of space freed

### Complete Example

```bash
# Scan for files older than 30 days, find large files over 200MB,
# save a report, and interactively clean
python3 mac_cleaner.py --scan --min-age 30 --large-files 200 --report report.txt --clean
```

## Command Line Options

```
--scan                    Perform system scan (required)
--clean                   Interactive cleaning mode (use after --scan)
--report FILE             Save report to specified file
--json FILE              Export results to JSON file
--min-age DAYS           Minimum age for cache files in days (default: 30)
--large-files MB         Large file threshold in MB (default: 100)
-v, --verbose            Verbose output showing all files found
```

## Safety Features

- **No Automatic Deletion**: The tool will never delete files without explicit user confirmation
- **Interactive Mode**: Review each category before deletion
- **Details View**: See exactly what will be deleted before confirming
- **Age Filtering**: Only shows cache files older than specified days (default: 30)
- **Permission Handling**: Gracefully handles permission errors
- **Colored Output**: Clear visual feedback using color coding

## Understanding the Report

The report shows:
- **Total potential space**: Total size of all files that could be removed
- **Categories**: Files grouped by type/location
- **Top items**: Largest files in each category (up to 10 shown)
- **Age information**: How old each file is (in days)

### Example Output

```
=== SCAN REPORT ===

Total potential space to reclaim: 15.43 GB

User Caches:
  Total size: 5.23 GB
  Items: 127
    - ChromeCache: 2.1 GB (45 days old)
    - SlackCache: 1.8 GB (60 days old)
    ... and 125 more items

Xcode Derived Data:
  Total size: 4.5 GB
  Items: 15
    - MyApp-abc123: 1.2 GB (120 days old)
    ...

Large Files:
  Total size: 3.2 GB
  Items: 8
    - old_video.mov: 1.5 GB (180 days old)
    ...
```

## What Should You Delete?

### Generally Safe to Delete
- Application caches (Chrome, Slack, etc.) - Apps will regenerate these
- Old logs (older than 30 days)
- Xcode DerivedData - Will be regenerated when building projects
- Homebrew cache - Only needed for installation rollback
- npm/yarn cache - Can be cleared and rebuilt
- Trash contents - Empty if you don't need to restore

### Use Caution
- Downloads folder - May contain files you still need
- Large files - Review each one individually
- iOS backups - Only delete if you have recent backups elsewhere

### Don't Delete Without Understanding
- System caches in `/Library` - Some may be needed by macOS
- Application Support files - May contain app settings and data

## Permissions

Some locations may require elevated permissions. The tool will:
- Skip directories it cannot access
- Show permission errors in verbose mode
- Continue scanning other locations

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Disclaimer

**USE AT YOUR OWN RISK**: This tool can permanently delete files. While it includes safety features and requires confirmation before deletion, you should:

1. Review the scan results carefully
2. Understand what you're deleting
3. Ensure you have backups of important data
4. Start with the report-only mode before using --clean

The authors are not responsible for any data loss resulting from use of this tool.

## License

MIT License - See LICENSE file for details

## Tips for Best Results

1. **Run regular scans**: Weekly or monthly scans help keep your Mac clean
2. **Start conservative**: Use higher `--min-age` values (60-90 days) initially
3. **Review large files manually**: Large files often need individual assessment
4. **Keep backups**: Always maintain backups before bulk deletion
5. **Use JSON export**: Export results to track disk usage over time
6. **Check before major updates**: Clean up before macOS updates to ensure enough space

## Troubleshooting

### "Permission denied" errors
Some system folders require administrative access. This is normal and the tool will skip these locations.

### Script won't run
Make sure you're using Python 3:
```bash
python3 --version  # Should show 3.6 or higher
```

### Colors not showing
If colors don't display properly, your terminal may not support ANSI color codes. The functionality will still work.

## Future Enhancements

Potential features for future versions:
- Duplicate file detection
- Automatic scheduling
- Browser extension data cleanup
- Steam/gaming cache detection
- More application-specific cleaning
- Whitelist/blacklist functionality
- Dry-run mode showing what would be deleted

## Support

For issues, questions, or suggestions, please open an issue in the repository.
