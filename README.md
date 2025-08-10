# LLM Codebase Crawler

A Python tool designed to create comprehensive directory snapshots for Large Language Model (LLM) consumption. This tool crawls through project directories, analyzes file structures, and generates detailed reports that are perfect for feeding into LLMs for code analysis, documentation generation, or project understanding.

## Features

- 🔍 **Smart Directory Crawling** - Recursively explores directories while excluding common non-essential folders
- 📁 **File Type Detection** - Uses `python-magic` to identify file types accurately
- 📊 **Detailed Metadata** - Provides file sizes, types, and structural information
- 🎯 **Focused Content** - Filters relevant files (Python, Markdown, config files, etc.)
- 📝 **LLM-Optimized Output** - Generates structured text perfect for LLM context
- ⚡ **Size Management** - Handles large files intelligently with configurable size limits
- 🚫 **Smart Exclusions** - Automatically excludes common directories like `.git`, `node_modules`, `__pycache__`

## Installation

1. Clone this repository:
```bash
git clone https://github.com/fabien0008/llm-codebase-crawler.git
cd llm-codebase-crawler
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### System Dependencies

The tool uses `python-magic` which requires the `libmagic` library:

**Ubuntu/Debian:**
```bash
sudo apt-get install libmagic1
```

**macOS:**
```bash
brew install libmagic
```

**Windows:**
```bash
pip install python-magic-bin
```

## Usage

### Basic Usage

Generate a complete directory snapshot:
```bash
python file_crawler.py /path/to/your/project
```

### List-Only Mode

Generate only the file hierarchy without contents:
```bash
python file_crawler.py /path/to/your/project --list-only
```

## Output

The tool generates a `directory_snapshot.txt` file containing:

1. **File Hierarchy** - Complete directory structure with file metadata
2. **Detailed Contents** - Full file contents for relevant files
3. **Omitted Files** - List of files excluded due to size or type restrictions

### Example Output Structure

```
Full File Hierarchy for: /your/project
==================================================

Note: The following directories are omitted: .git, __pycache__, logs, tests, venv

Directory: /your/project
  - main.py (Size: 1234 bytes, Type: Python source, ASCII text)
  - README.md (Size: 2345 bytes, Type: ASCII text)

Detailed Structure and Contents
==================================================

Directory: /your/project
--------------------------------------------------
File: main.py (Size: 1234 bytes, Type: Python source, ASCII text)
Content:
```python
# Your file content here
```

File: README.md (Size: 2345 bytes, Type: ASCII text)
Content:
```
# Your README content here
```
```

## Configuration

### Supported File Extensions

The tool currently focuses on these file types:
- Python files (`.py`)
- Documentation (`.md`, `.txt`)
- Configuration files (`.yml`, `.yaml`, `.json`)
- Web files (`.html`, `.css`, `.js`)
- Files without extensions (e.g., `Dockerfile`)

### Excluded Directories

By default, these directories are excluded:
- `.git` - Git repository data
- `logs` - Log files
- `data` - Data directories
- `tests` - Test directories
- `test_env` - Test environments
- `venv` - Virtual environments
- `__pycache__` - Python cache files

### Size Limits

- Files larger than 30,000 bytes are listed but their contents are omitted
- Binary files are detected and their contents are not included

## Use Cases

### For LLM Analysis
Perfect for providing comprehensive codebase context to LLMs for:
- Code review and analysis
- Documentation generation
- Architecture understanding
- Refactoring suggestions
- Bug hunting

### For Documentation
Generate project snapshots for:
- Project onboarding
- Code handovers
- Architecture documentation
- Backup documentation

### For Development
Useful for:
- Project structure analysis
- Dependency mapping
- File organization review

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the [MIT License](LICENSE).

## Roadmap

- [ ] Configurable file extensions and exclusion patterns
- [ ] Multiple output formats (JSON, Markdown, HTML)
- [ ] Progress bars for large directories
- [ ] Custom output file naming
- [ ] Configuration file support
- [ ] Plugin system for custom processors