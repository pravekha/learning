# Quick Start Guide

Get started with Mac Cleaning Tool in 5 minutes!

## Step 1: Check Python Version

```bash
python3 --version
```

Make sure you have Python 3.6 or higher installed.

## Step 2: Run Your First Scan

```bash
python3 mac_cleaner.py --scan
```

This will scan your Mac and show you a report of files that can be cleaned.

## Step 3: Save a Report

```bash
python3 mac_cleaner.py --scan --report my_scan.txt
```

This saves the results to a file you can review later.

## Step 4: (Optional) Clean Up Files

**⚠️ Only do this after reviewing the scan results!**

```bash
python3 mac_cleaner.py --scan --clean
```

This will let you interactively choose which categories of files to delete.

## Common Use Cases

### Weekly Cleanup
```bash
# Show files older than 7 days
python3 mac_cleaner.py --scan --min-age 7
```

### Find Large Files Only
```bash
# Find files larger than 500MB
python3 mac_cleaner.py --scan --large-files 500
```

### Before macOS Update
```bash
# Full scan with detailed output and report
python3 mac_cleaner.py --scan -v --report pre_update_scan.txt
```

### Developer Cleanup
This is especially useful for developers as it finds:
- Xcode DerivedData
- npm/yarn caches
- Homebrew caches
- Old iOS backups

```bash
python3 mac_cleaner.py --scan --min-age 60
```

## Understanding the Output

### Color Coding
- **Green**: Size information
- **Blue**: Category headers
- **Yellow**: Warnings and skipped items
- **Red**: Errors

### Size Units
- Automatically shows appropriate units (KB, MB, GB, TB)
- Sorted by size (largest first)

## Safety Tips

1. **Start with scanning only** - Don't use `--clean` the first time
2. **Review the report** - Understand what will be deleted
3. **Use higher --min-age values** - Start with 60-90 days
4. **Check large files individually** - May include important videos/photos
5. **Keep backups** - Always maintain current backups

## What to Expect

### Typical Findings
On an average Mac, you might find:
- 2-10 GB in application caches
- 1-5 GB in Xcode DerivedData (if you're a developer)
- 500MB-2GB in Homebrew/npm caches (if you're a developer)
- 1-20 GB in Downloads folder
- Various amounts in Trash

### Processing Time
- Quick scan: 1-2 minutes
- Full scan with large file detection: 5-15 minutes
- Depends on number of files and disk speed

## Need Help?

- Run with `--help` to see all options
- Use `-v` for verbose output to see what's being scanned
- Check README.md for detailed documentation
- Report issues in the GitHub repository

## Example Session

```bash
# 1. First scan to see what's there
python3 mac_cleaner.py --scan

# Output shows:
# Total potential space to reclaim: 8.52 GB
# User Caches: 3.2 GB
# Xcode Derived Data: 2.1 GB
# ...

# 2. Save detailed report
python3 mac_cleaner.py --scan --report cleanup_2025.txt

# 3. Review the report and decide what to clean

# 4. Run interactive cleanup
python3 mac_cleaner.py --scan --clean

# During cleanup:
# - Review each category
# - Type 'details' to see what will be deleted
# - Type 'y' to confirm deletion
# - Type 'n' to skip

# 5. Verify freed space
# The tool will show: "Total space freed: 6.2 GB"
```

## Next Steps

- Set up a monthly reminder to run scans
- Create a script to automate reporting
- Customize the scan locations in the code if needed
- Share your results and contribute improvements!
