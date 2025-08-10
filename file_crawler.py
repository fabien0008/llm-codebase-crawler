#!/usr/bin/env python3
"""
LLM Codebase Crawler - A tool to create comprehensive directory snapshots.

This tool crawls through project directories and generates structured reports
that are optimized for Large Language Model consumption.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

try:
    import magic
except ImportError:
    print("Error: python-magic is required. Install it with: pip install python-magic")
    sys.exit(1)

class FileCrawler:
    """
    A configurable file crawler that generates directory snapshots for LLM consumption.
    """
    
    DEFAULT_EXCLUDE_DIRS = {
        '.git', 'logs', 'data', 'tests', 'test_env', 'venv', '__pycache__',
        'node_modules', '.venv', 'env', 'ENV', 'build', 'dist', '.pytest_cache',
        '.tox', '.coverage', 'htmlcov'
    }
    
    DEFAULT_RELEVANT_EXTS = {
        '.py', '.md', '.txt', '.yml', '.yaml', '.json', '.html', '.css', '.js',
        '.ts', '.tsx', '.jsx', '.go', '.rs', '.java', '.cpp', '.c', '.h',
        '.sh', '.dockerfile', '.env', '.toml', '.ini', '.cfg', ''
    }
    
    def __init__(self, 
                 max_size: int = 30000,
                 exclude_dirs: Optional[Set[str]] = None,
                 relevant_exts: Optional[Set[str]] = None,
                 output_format: str = 'txt'):
        self.max_size = max_size
        self.exclude_dirs = exclude_dirs or self.DEFAULT_EXCLUDE_DIRS.copy()
        self.relevant_exts = relevant_exts or self.DEFAULT_RELEVANT_EXTS.copy()
        self.output_format = output_format
        self.stats = {
            'total_files': 0,
            'processed_files': 0,
            'omitted_files': 0,
            'binary_files': 0,
            'large_files': 0
        }
    
    def _is_relevant_file(self, filename: str) -> bool:
        """Check if a file should be processed based on its extension."""
        return any(filename.lower().endswith(ext) for ext in self.relevant_exts)
    
    def _get_file_info(self, file_path: str) -> Tuple[int, str]:
        """Get file size and type information."""
        try:
            size = os.path.getsize(file_path)
            file_type = magic.from_file(file_path)
            return size, file_type
        except Exception as e:
            return 0, f"Error: {str(e)}"
    
    def _read_file_content(self, file_path: str, file_size: int, file_type: str) -> str:
        """Read file content with proper error handling."""
        if file_size >= self.max_size:
            self.stats['large_files'] += 1
            return f"[Omitted - Size exceeds {self.max_size} bytes]"
        
        if 'binary' in file_type.lower():
            self.stats['binary_files'] += 1
            return "[Binary - Content not displayed]"
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f"[Decoded with latin-1]\n{f.read()}"
            except Exception as e:
                return f"[Error reading content: {e}]"
        except Exception as e:
            return f"[Error reading content: {e}]"

    def crawl_directory(self, path: str, list_only: bool = False, output_file: Optional[str] = None) -> Dict:
        """
        Crawl a directory and generate a comprehensive snapshot.
        
        Args:
            path: Directory path to crawl
            list_only: If True, only generate file hierarchy without contents
            output_file: Optional custom output filename
        
        Returns:
            Dictionary containing crawl results and statistics
        """
        if not os.path.isdir(path):
            raise ValueError(f"Invalid directory path: {path}")
        
        path = os.path.abspath(path)
        output = []
        omitted_files = []
        
        # Reset stats
        self.stats = {key: 0 for key in self.stats}
        
        # Header
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        output.append(f"File Crawler Report for: {path}")
        output.append(f"Generated: {timestamp}")
        output.append(f"{'=' * 60}\n")
        output.append(f"Excluded directories: {', '.join(sorted(self.exclude_dirs))}")
        output.append(f"Relevant extensions: {', '.join(sorted(ext for ext in self.relevant_exts if ext))}")
        output.append(f"Max file size: {self.max_size:,} bytes\n")

        # File hierarchy
        output.append("📁 Directory Structure")
        output.append("-" * 30)
        
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]
            
            rel_path = os.path.relpath(root, path)
            dir_display = rel_path if rel_path != '.' else Path(path).name
            output.append(f"\n📂 {dir_display}")
            
            relevant_files = [f for f in files if self._is_relevant_file(f)]
            self.stats['total_files'] += len(relevant_files)
            
            for file in relevant_files:
                file_path = os.path.join(root, file)
                size, file_type = self._get_file_info(file_path)
                file_display = os.path.join(rel_path, file) if rel_path != '.' else file
                output.append(f"  📄 {file_display} ({size:,} bytes, {file_type})")

        # Detailed content (if requested)
        if not list_only:
            output.append(f"\n\n📖 File Contents")
            output.append("=" * 30)
            
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d not in self.exclude_dirs]
                
                rel_path = os.path.relpath(root, path)
                relevant_files = [f for f in files if self._is_relevant_file(f)]
                
                if not relevant_files:
                    continue
                
                dir_display = rel_path if rel_path != '.' else Path(path).name
                output.append(f"\n\n📂 Directory: {dir_display}")
                output.append("-" * 50)
                
                for file in relevant_files:
                    file_path = os.path.join(root, file)
                    file_size, file_type = self._get_file_info(file_path)
                    file_display = os.path.join(rel_path, file) if rel_path != '.' else file
                    
                    output.append(f"\n📄 File: {file_display}")
                    output.append(f"   Size: {file_size:,} bytes | Type: {file_type}")
                    output.append("   Content:")
                    
                    content = self._read_file_content(file_path, file_size, file_type)
                    
                    if content.startswith('['):
                        output.append(f"   {content}")
                        if 'Omitted' in content:
                            omitted_files.append(f"{file_display} (Size exceeds {self.max_size:,} bytes)")
                            self.stats['omitted_files'] += 1
                    else:
                        output.append("   ```")
                        output.append(content)
                        output.append("   ```")
                        self.stats['processed_files'] += 1

        # Statistics and omitted files
        output.append(f"\n\n📊 Summary")
        output.append("=" * 20)
        output.append(f"Total files found: {self.stats['total_files']}")
        output.append(f"Files processed: {self.stats['processed_files']}")
        output.append(f"Files omitted (large): {self.stats['large_files']}")
        output.append(f"Binary files skipped: {self.stats['binary_files']}")
        
        if omitted_files:
            output.append(f"\n🚫 Omitted Files")
            output.append("-" * 20)
            output.extend(omitted_files)
        
        # Generate output
        content = '\n'.join(output)
        
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"directory_snapshot_{timestamp}.txt"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        result = {
            'output_file': output_file,
            'stats': self.stats.copy(),
            'content': content if list_only else None  # Only include content for list-only mode
        }
        
        print(f"✅ Snapshot saved to {output_file}")
        print(f"📊 Processed {self.stats['processed_files']}/{self.stats['total_files']} files")
        
        return result


def main():
    """Main entry point for the file crawler."""
    parser = argparse.ArgumentParser(
        description="Generate comprehensive directory snapshots for LLM consumption",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s /path/to/project
  %(prog)s /path/to/project --list-only
  %(prog)s /path/to/project --max-size 50000 --output report.txt
  %(prog)s /path/to/project --exclude-dirs build dist --include-exts .py .md
        """
    )
    
    parser.add_argument('path', help='Directory path to crawl')
    parser.add_argument('--list-only', action='store_true',
                       help='Generate only file hierarchy without contents')
    parser.add_argument('--max-size', type=int, default=30000,
                       help='Maximum file size to include content (default: 30000)')
    parser.add_argument('--output', '-o', help='Output filename')
    parser.add_argument('--exclude-dirs', nargs='+',
                       help='Additional directories to exclude')
    parser.add_argument('--include-exts', nargs='+',
                       help='File extensions to include (overrides defaults)')
    parser.add_argument('--format', choices=['txt', 'json'], default='txt',
                       help='Output format (default: txt)')
    parser.add_argument('--version', action='version', version='LLM Codebase Crawler 2.0.0')
    
    args = parser.parse_args()
    
    try:
        # Configure crawler
        exclude_dirs = FileCrawler.DEFAULT_EXCLUDE_DIRS.copy()
        if args.exclude_dirs:
            exclude_dirs.update(args.exclude_dirs)
        
        relevant_exts = FileCrawler.DEFAULT_RELEVANT_EXTS.copy()
        if args.include_exts:
            relevant_exts = set(args.include_exts)
        
        crawler = FileCrawler(
            max_size=args.max_size,
            exclude_dirs=exclude_dirs,
            relevant_exts=relevant_exts,
            output_format=args.format
        )
        
        # Crawl directory
        result = crawler.crawl_directory(
            path=args.path,
            list_only=args.list_only,
            output_file=args.output
        )
        
        return 0
        
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

