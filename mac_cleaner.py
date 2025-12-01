#!/usr/bin/env python3
"""
Mac Cleaning Tool - Find and remove unnecessary files to free up disk space
"""

import os
import sys
import argparse
import json
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
import shutil


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'


class MacCleaner:
    """Main class for Mac cleaning operations"""

    def __init__(self, verbose=False):
        self.verbose = verbose
        self.home = Path.home()
        self.scan_results = defaultdict(list)
        self.total_size = 0

        # Common locations to scan for unnecessary files
        self.scan_locations = {
            'user_caches': self.home / 'Library' / 'Caches',
            'user_logs': self.home / 'Library' / 'Logs',
            'downloads': self.home / 'Downloads',
            'trash': self.home / '.Trash',
            'xcode_derived_data': self.home / 'Library' / 'Developer' / 'Xcode' / 'DerivedData',
            'ios_backups': self.home / 'Library' / 'Application Support' / 'MobileSync' / 'Backup',
            'homebrew_cache': Path('/Library/Caches/Homebrew') if os.path.exists('/Library/Caches/Homebrew') else None,
            'npm_cache': self.home / '.npm',
            'yarn_cache': self.home / '.yarn' / 'cache',
            'pip_cache': self.home / 'Library' / 'Caches' / 'pip',
            'docker_containers': Path('/var/lib/docker') if os.path.exists('/var/lib/docker') else None,
        }

        # Application-specific caches
        self.app_caches = {
            'Chrome': self.home / 'Library' / 'Caches' / 'Google' / 'Chrome',
            'Firefox': self.home / 'Library' / 'Caches' / 'Firefox',
            'Safari': self.home / 'Library' / 'Caches' / 'com.apple.Safari',
            'Slack': self.home / 'Library' / 'Application Support' / 'Slack' / 'Cache',
            'VSCode': self.home / 'Library' / 'Caches' / 'com.microsoft.VSCode',
            'Spotify': self.home / 'Library' / 'Caches' / 'com.spotify.client',
        }

    def format_size(self, size_bytes):
        """Convert bytes to human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"

    def get_dir_size(self, path):
        """Calculate total size of directory"""
        total = 0
        try:
            if path.is_file():
                return path.stat().st_size

            for entry in path.rglob('*'):
                try:
                    if entry.is_file():
                        total += entry.stat().st_size
                except (PermissionError, OSError):
                    continue
        except (PermissionError, OSError):
            pass
        return total

    def get_file_age_days(self, path):
        """Get file age in days"""
        try:
            mtime = path.stat().st_mtime
            age = datetime.now() - datetime.fromtimestamp(mtime)
            return age.days
        except (OSError, PermissionError):
            return 0

    def scan_location(self, location_name, path, min_age_days=0):
        """Scan a specific location for files"""
        if path is None or not path.exists():
            if self.verbose:
                print(f"{Colors.YELLOW}Skipping {location_name}: path not found{Colors.END}")
            return

        print(f"\n{Colors.CYAN}Scanning {location_name}...{Colors.END}")

        try:
            if path.is_file():
                size = path.stat().st_size
                age = self.get_file_age_days(path)

                if age >= min_age_days:
                    self.scan_results[location_name].append({
                        'path': str(path),
                        'size': size,
                        'age_days': age,
                        'type': 'file'
                    })
                    self.total_size += size
            else:
                # Scan directory contents
                items = []
                try:
                    items = list(path.iterdir())
                except PermissionError:
                    print(f"{Colors.RED}  Permission denied{Colors.END}")
                    return

                for item in items:
                    try:
                        size = self.get_dir_size(item)
                        age = self.get_file_age_days(item)

                        if size > 0 and age >= min_age_days:
                            item_type = 'directory' if item.is_dir() else 'file'
                            self.scan_results[location_name].append({
                                'path': str(item),
                                'size': size,
                                'age_days': age,
                                'type': item_type
                            })
                            self.total_size += size

                            if self.verbose:
                                print(f"  Found: {item.name} ({self.format_size(size)}, {age} days old)")
                    except (PermissionError, OSError) as e:
                        if self.verbose:
                            print(f"{Colors.YELLOW}  Skipped {item.name}: {str(e)}{Colors.END}")
                        continue

                if items:
                    print(f"{Colors.GREEN}  Found {len(self.scan_results[location_name])} items{Colors.END}")

        except Exception as e:
            print(f"{Colors.RED}Error scanning {location_name}: {str(e)}{Colors.END}")

    def scan_large_files(self, min_size_mb=100, search_paths=None):
        """Find large files across the system"""
        print(f"\n{Colors.CYAN}Scanning for large files (>{min_size_mb}MB)...{Colors.END}")

        if search_paths is None:
            search_paths = [
                self.home / 'Documents',
                self.home / 'Downloads',
                self.home / 'Desktop',
                self.home / 'Movies',
                self.home / 'Music',
            ]

        min_size_bytes = min_size_mb * 1024 * 1024
        large_files = []

        for search_path in search_paths:
            if not search_path.exists():
                continue

            print(f"  Searching in {search_path}...")
            try:
                for entry in search_path.rglob('*'):
                    try:
                        if entry.is_file() and entry.stat().st_size > min_size_bytes:
                            large_files.append({
                                'path': str(entry),
                                'size': entry.stat().st_size,
                                'age_days': self.get_file_age_days(entry),
                                'type': 'file'
                            })

                            if self.verbose:
                                print(f"    Found: {entry.name} ({self.format_size(entry.stat().st_size)})")
                    except (PermissionError, OSError):
                        continue
            except (PermissionError, OSError):
                print(f"{Colors.YELLOW}  Permission denied for {search_path}{Colors.END}")
                continue

        if large_files:
            self.scan_results['large_files'] = large_files
            print(f"{Colors.GREEN}  Found {len(large_files)} large files{Colors.END}")

        return large_files

    def full_scan(self, min_age_days=30, large_file_threshold_mb=100):
        """Perform a full system scan"""
        print(f"{Colors.BOLD}{Colors.HEADER}=== Mac Cleaning Tool - Full Scan ==={Colors.END}\n")
        print(f"Minimum age for cache files: {min_age_days} days")
        print(f"Large file threshold: {large_file_threshold_mb}MB\n")

        # Scan common locations
        for name, path in self.scan_locations.items():
            self.scan_location(name, path, min_age_days)

        # Scan application caches
        print(f"\n{Colors.CYAN}Scanning application caches...{Colors.END}")
        for app_name, path in self.app_caches.items():
            if path and path.exists():
                self.scan_location(f'{app_name}_cache', path, min_age_days)

        # Scan for large files
        self.scan_large_files(large_file_threshold_mb)

    def generate_report(self, output_file=None):
        """Generate a detailed report of findings"""
        report_lines = []
        report_lines.append(f"\n{Colors.BOLD}{Colors.HEADER}=== SCAN REPORT ==={Colors.END}\n")
        report_lines.append(f"Total potential space to reclaim: {Colors.BOLD}{Colors.GREEN}{self.format_size(self.total_size)}{Colors.END}\n")

        # Sort categories by size
        categories_by_size = sorted(
            self.scan_results.items(),
            key=lambda x: sum(item['size'] for item in x[1]),
            reverse=True
        )

        for category, items in categories_by_size:
            if not items:
                continue

            category_size = sum(item['size'] for item in items)
            report_lines.append(f"\n{Colors.BOLD}{Colors.BLUE}{category.replace('_', ' ').title()}:{Colors.END}")
            report_lines.append(f"  Total size: {self.format_size(category_size)}")
            report_lines.append(f"  Items: {len(items)}")

            # Sort items by size within category
            sorted_items = sorted(items, key=lambda x: x['size'], reverse=True)

            # Show top 10 items
            for item in sorted_items[:10]:
                path = Path(item['path'])
                report_lines.append(
                    f"    - {path.name[:50]}: {self.format_size(item['size'])} "
                    f"({item['age_days']} days old)"
                )

            if len(sorted_items) > 10:
                report_lines.append(f"    ... and {len(sorted_items) - 10} more items")

        # Print report
        report_text = '\n'.join(report_lines)
        print(report_text)

        # Save to file if requested
        if output_file:
            plain_report = '\n'.join([line.replace(Colors.BOLD, '').replace(Colors.HEADER, '')
                                     .replace(Colors.END, '').replace(Colors.BLUE, '')
                                     .replace(Colors.GREEN, '').replace(Colors.CYAN, '')
                                     for line in report_lines])
            with open(output_file, 'w') as f:
                f.write(plain_report)
            print(f"\n{Colors.GREEN}Report saved to: {output_file}{Colors.END}")

        return report_text

    def export_json(self, output_file):
        """Export scan results to JSON"""
        data = {
            'scan_date': datetime.now().isoformat(),
            'total_size_bytes': self.total_size,
            'total_size_formatted': self.format_size(self.total_size),
            'categories': {}
        }

        for category, items in self.scan_results.items():
            data['categories'][category] = {
                'count': len(items),
                'total_size': sum(item['size'] for item in items),
                'items': items
            }

        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)

        print(f"{Colors.GREEN}JSON report saved to: {output_file}{Colors.END}")

    def interactive_clean(self):
        """Interactive cleaning mode with user confirmation"""
        print(f"\n{Colors.BOLD}{Colors.HEADER}=== Interactive Cleaning Mode ==={Colors.END}\n")
        print(f"{Colors.YELLOW}WARNING: This will permanently delete files. Use with caution!{Colors.END}\n")

        categories_by_size = sorted(
            self.scan_results.items(),
            key=lambda x: sum(item['size'] for item in x[1]),
            reverse=True
        )

        total_deleted = 0
        total_freed = 0

        for category, items in categories_by_size:
            if not items:
                continue

            category_size = sum(item['size'] for item in items)
            print(f"\n{Colors.BOLD}{Colors.BLUE}{category.replace('_', ' ').title()}:{Colors.END}")
            print(f"  Items: {len(items)} ({self.format_size(category_size)})")

            response = input(f"  Clean this category? (y/n/details): ").lower().strip()

            if response == 'details':
                for item in sorted(items, key=lambda x: x['size'], reverse=True)[:20]:
                    print(f"    - {Path(item['path']).name}: {self.format_size(item['size'])}")
                response = input(f"  Clean this category? (y/n): ").lower().strip()

            if response == 'y':
                for item in items:
                    try:
                        path = Path(item['path'])
                        if path.exists():
                            if path.is_dir():
                                shutil.rmtree(path)
                            else:
                                path.unlink()
                            total_deleted += 1
                            total_freed += item['size']
                            if self.verbose:
                                print(f"{Colors.GREEN}    Deleted: {path.name}{Colors.END}")
                    except Exception as e:
                        print(f"{Colors.RED}    Error deleting {item['path']}: {str(e)}{Colors.END}")

                print(f"{Colors.GREEN}  Cleaned {total_deleted} items from this category{Colors.END}")

        print(f"\n{Colors.BOLD}{Colors.GREEN}=== Cleaning Complete ==={Colors.END}")
        print(f"Total items deleted: {total_deleted}")
        print(f"Total space freed: {self.format_size(total_freed)}")


def main():
    parser = argparse.ArgumentParser(
        description='Mac Cleaning Tool - Find and remove unnecessary files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --scan                    # Perform a full scan
  %(prog)s --scan --report out.txt   # Scan and save report
  %(prog)s --scan --json out.json    # Export results to JSON
  %(prog)s --scan --clean            # Scan and interactively clean
  %(prog)s --scan --min-age 60       # Only show files older than 60 days
  %(prog)s --scan --large-files 500  # Find files larger than 500MB
        """
    )

    parser.add_argument('--scan', action='store_true', help='Perform system scan')
    parser.add_argument('--clean', action='store_true', help='Interactive cleaning mode (use after --scan)')
    parser.add_argument('--report', type=str, metavar='FILE', help='Save report to file')
    parser.add_argument('--json', type=str, metavar='FILE', help='Export results to JSON')
    parser.add_argument('--min-age', type=int, default=30, metavar='DAYS',
                       help='Minimum age for cache files in days (default: 30)')
    parser.add_argument('--large-files', type=int, default=100, metavar='MB',
                       help='Large file threshold in MB (default: 100)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    if not args.scan:
        parser.print_help()
        return

    cleaner = MacCleaner(verbose=args.verbose)

    # Perform scan
    cleaner.full_scan(min_age_days=args.min_age, large_file_threshold_mb=args.large_files)

    # Generate report
    cleaner.generate_report(output_file=args.report)

    # Export to JSON if requested
    if args.json:
        cleaner.export_json(args.json)

    # Interactive cleaning if requested
    if args.clean:
        confirm = input(f"\n{Colors.YELLOW}Proceed to interactive cleaning? (yes/no): {Colors.END}").lower()
        if confirm == 'yes':
            cleaner.interactive_clean()
        else:
            print("Cleaning cancelled.")


if __name__ == '__main__':
    main()
