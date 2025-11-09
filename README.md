# SEC-EDGAR Downloader & Parser

> Enhanced fork of [sec-edgar/sec-edgar](https://github.com/sec-edgar/sec-edgar) with command-line tools, automatic parsing, and configuration management.

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)

## Features

### ✨ What's New in This Fork

- **🚀 CLI Tool** - Download filings with command-line parameters (no code editing!)
- **📄 Auto-Parsing** - Converts complex iXBRL files to human-readable text
- **⚙️ Configuration** - `.env` file for easy settings management
- **🔍 Interactive Explorer** - Browse downloaded filings interactively
- **🌐 SEC Viewer URLs** - Get links to SEC's online rendered versions
- **📚 Comprehensive Guides** - Documentation for every use case

### 🎯 Original Features

- Download SEC filings for any public company
- Support for 800+ filing types (10-K, 10-Q, 8-K, etc.)
- Async downloads with automatic rate limiting
- Batch processing for multiple companies
- Date range filtering

---

## Quick Start

### Installation

```bash
# Clone this repository
git clone https://github.com/YOUR_USERNAME/sec-edgar.git
cd sec-edgar

# Install in development mode
pip install -e .

# Configure your settings
cp .env.example .env
# Edit .env with your name and email
```

### Basic Usage

```bash
# Download Apple's latest 5 annual reports
python download_filings.py --tickers aapl --type 10-K --count 5

# Download quarterly reports for multiple companies
python download_filings.py --tickers aapl msft googl --type 10-Q --count 3

# Download with date range
python download_filings.py --tickers tsla --type 8-K --start 2024-01-01
```

That's it! Files are downloaded to `./sec_filings/` with readable versions automatically created.

---

## Table of Contents

- [Installation](#installation)
- [Configuration](#configuration)
- [CLI Usage](#cli-usage)
- [Python API](#python-api)
- [Tools](#tools)
- [Filing Types](#filing-types)
- [Documentation](#documentation)
- [Examples](#examples)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## Installation

### Requirements

- Python 3.8+
- pip

### Install from Source

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/sec-edgar.git
cd sec-edgar

# Install dependencies and package
pip install -e .
```

### Install Original Package

To install the original (unmodified) package from PyPI:

```bash
pip install secedgar
```

---

## Configuration

### 1. Create `.env` File

```bash
cp .env.example .env
```

### 2. Edit `.env`

```env
# Required: Your identification for SEC EDGAR API
USER_NAME=Your Name
USER_EMAIL=your.email@example.com

# Optional: Where to save filings
DOWNLOAD_DIR=./sec_filings

# Optional: Network settings
RETRY_COUNT=3
BATCH_SIZE=10
BACKOFF_FACTOR=0
RATE_LIMIT=10
```

> **Important**: The SEC requires you to identify yourself via a User-Agent header. See their [fair access policy](https://www.sec.gov/os/accessing-edgar-data).

### 3. Validate Configuration

```bash
python -c "from config import Config; Config.validate()"
```

---

## CLI Usage

### Command Syntax

```bash
python download_filings.py [OPTIONS]
```

### Options

| Option | Short | Description | Required |
|--------|-------|-------------|----------|
| `--tickers` | `-t` | Company ticker(s) or CIK(s) | ✅ Yes |
| `--type` | | Filing type (e.g., 10-K, 10-Q) | ❌ No |
| `--start` | | Start date (YYYY-MM-DD) | ❌ No |
| `--end` | | End date (YYYY-MM-DD) | ❌ No |
| `--count` | `-c` | Max filings per ticker | ❌ No |
| `--no-convert` | | Skip conversion to readable | ❌ No |
| `--output` | `-o` | Output directory | ❌ No |

### Examples

#### Download Annual Reports

```bash
# Single company
python download_filings.py --tickers aapl --type 10-K --count 5

# Multiple companies
python download_filings.py --tickers aapl msft googl --type 10-K --count 2
```

#### Download with Date Range

```bash
# All 2024 8-K filings for Tesla
python download_filings.py --tickers tsla --type 8-K \
  --start 2024-01-01 --end 2024-12-31
```

#### Download All Filing Types

```bash
# Get last 20 filings of any type
python download_filings.py --tickers nvda --count 20
```

#### Custom Output Directory

```bash
python download_filings.py --tickers meta --type 10-Q \
  --output ./my_research --count 3
```

### Get Help

```bash
python download_filings.py --help
```

---

## Python API

### Basic Example

```python
from datetime import date
from secedgar import filings, FilingType
from config import get_user_agent, get_download_dir

# Download Apple's 10-K filings
my_filings = filings(
    cik_lookup="aapl",
    filing_type=FilingType.FILING_10K,
    start_date=date(2020, 1, 1),
    count=5,
    user_agent=get_user_agent()  # From .env
)

# Save to configured directory
my_filings.save(str(get_download_dir()))
```

### Using All Config Settings

```python
from secedgar import filings, FilingType
from config import Config

# Use all settings from .env
my_filings = filings(
    cik_lookup="msft",
    filing_type=FilingType.FILING_10Q,
    **Config.get_network_client_kwargs()
)

my_filings.save(str(Config.ensure_download_dir()))
```

### Parse Downloaded Filings

```python
from filing_parser import FilingParser

# Parse a filing to readable text
parser = FilingParser('sec_filings/aapl/10-K/0000320193-24-000123.txt')

# Get metadata
metadata = parser.get_metadata()
print(f"Company: {metadata['company_name']}")
print(f"Filing Date: {metadata['filing_date']}")

# Extract readable text
text = parser.extract_main_document_text()

# Save readable version
parser.save_readable_text('readable_output.txt')
```

---

## Tools

This fork includes several command-line tools:

### 1. `download_filings.py` - CLI Downloader

Download filings with command-line parameters.

```bash
python download_filings.py --tickers aapl --type 10-K --count 5
```

[Full CLI documentation →](CLI_QUICKSTART.md)

### 2. `explore_filings.py` - Interactive Browser

Browse and explore downloaded filings interactively.

```bash
python explore_filings.py
```

Features:
- List all downloaded filings
- View metadata
- Extract sections (Item 1, 1A, 7, etc.)
- Get SEC viewer URLs

### 3. `filing_viewer.py` - SEC Viewer URLs

Get URLs to view filings on SEC's website (cleanest rendering).

```bash
python filing_viewer.py sec_filings/aapl/10-K/0000320193-24-000123.txt
```

Output:
```
📄 View Rendered Filing (Most Readable):
   https://www.sec.gov/cgi-bin/viewer?action=view&cik=0000320193&...
```

### 4. `filing_parser.py` - Parser Library

Python library for parsing individual filings.

```python
from filing_parser import FilingParser

parser = FilingParser('path/to/filing.txt')
text = parser.extract_main_document_text()
parser.save_readable_text('output.txt')
```

### 5. `download_and_parse.py` - Example Script

Pre-configured examples showing various download scenarios.

```bash
python download_and_parse.py
```

---

## Filing Types

### Common Filing Types

| Type | Description | Use Case |
|------|-------------|----------|
| **10-K** | Annual report | Complete financials, comprehensive analysis |
| **10-Q** | Quarterly report | Quarterly financials and updates |
| **8-K** | Current report | Major events, earnings, M&A |
| **DEF 14A** | Proxy statement | Shareholder voting, executive compensation |
| **S-1** | IPO registration | New public companies |
| **4** | Insider trading | Executive stock transactions |
| **13F-HR** | Institutional holdings | What funds own (quarterly) |

### Using Filing Types

```bash
# CLI
python download_filings.py --tickers aapl --type 10-K

# Python
from secedgar import FilingType
filing_type=FilingType.FILING_10K
```

### Full List

See [filing_types.py](secedgar/core/filing_types.py) for 800+ supported filing types.

---

## Documentation

### Quick Guides

- **[CLI Quick Start](CLI_QUICKSTART.md)** - Get started with CLI tool
- **[Setup Guide](SETUP.md)** - Detailed installation and configuration
- **[Usage Examples](USAGE_EXAMPLES.md)** - 40+ usage examples

### In-Depth Guides

- **[Parsing Guide](PARSING_GUIDE.md)** - How to parse downloaded filings
- **[iXBRL Guide](IXBRL_GUIDE.md)** - Understanding modern XBRL filings
- **[API Walkthrough](API_WALKTHROUGH.md)** - Complete SEC API documentation

### Reference

- **[API Flow Diagram](API_FLOW_DIAGRAM.txt)** - Visual request flow
- **[Official Docs](https://sec-edgar.github.io/sec-edgar)** - Original documentation

---

## Examples

### Example 1: Batch Download for Portfolio

```bash
# Download latest 10-K for multiple companies
python download_filings.py \
  --tickers aapl msft googl amzn meta tsla nvda \
  --type 10-K \
  --count 1
```

### Example 2: Historical Analysis

```bash
# Get 5 years of quarterly reports
python download_filings.py \
  --tickers aapl \
  --type 10-Q \
  --start 2019-01-01 \
  --end 2024-12-31
```

### Example 3: Event Monitoring

```bash
# Track major events via 8-K filings
python download_filings.py \
  --tickers tsla \
  --type 8-K \
  --start 2024-01-01 \
  --count 50
```

### Example 4: Insider Trading

```python
from secedgar import filings, FilingType
from config import Config

# Download Form 4 (insider trading)
insider_filings = filings(
    cik_lookup="aapl",
    filing_type=FilingType.FILING_4,
    count=100,
    **Config.get_network_client_kwargs()
)

insider_filings.save('./insider_trading')
```

### Example 5: IPO Research

```bash
# Download S-1 registration statements
python download_filings.py \
  --tickers rivn \
  --type S-1 \
  --count 10
```

---

## Troubleshooting

### "Configuration Error: Please configure USER_NAME and USER_EMAIL"

Edit `.env` file and add your name and email:

```env
USER_NAME=John Doe
USER_EMAIL=john.doe@example.com
```

### "No filings found"

- Check ticker spelling (use lowercase: `aapl` not `AAPL`)
- Try wider date range: `--start 2020-01-01`
- Verify filing type exists for that company
- Some companies use different ticker symbols

### 429 Rate Limit Error

SEC has temporarily banned your IP for 10 minutes.

**Solution**: Wait 10 minutes before retrying.

**Prevention**:
- The tool automatically limits to 10 requests/second
- Don't run multiple instances simultaneously
- Don't modify `RATE_LIMIT` above 10 in `.env`

### iXBRL/XML Noise in Files

Modern filings (2019+) use iXBRL format with embedded XML tags.

**Solution**:
1. Use readable versions: `*_readable.txt` files
2. Or get SEC viewer URL: `python filing_viewer.py <file>`
3. See [iXBRL Guide](IXBRL_GUIDE.md) for details

### Unicode Errors on Windows

Already fixed! Special characters replaced with `[OK]`.

### Import Errors

Make sure you're in the project directory:
```bash
cd /path/to/sec-edgar
python download_filings.py ...
```

Or install the package:
```bash
pip install -e .
```

---

## File Organization

### Downloaded Files Structure

```
sec_filings/
├── aapl/
│   ├── 10-K/
│   │   ├── 0000320193-24-000123.txt              # Raw filing
│   │   ├── 0000320193-24-000123.txt_readable.txt # Readable version
│   │   ├── 0000320193-23-000106.txt
│   │   └── 0000320193-23-000106.txt_readable.txt
│   └── 10-Q/
│       └── ...
├── msft/
│   └── 10-K/
│       └── ...
└── tsla/
    └── 8-K/
        └── ...
```

### What Each File Contains

- **`.txt`** - Raw SEC filing (9-12 MB, contains XBRL/HTML)
- **`.txt_readable.txt`** - Parsed, human-readable version (200-300 KB)

### Reading Files

```bash
# Windows
notepad "sec_filings\aapl\10-K\*_readable.txt"

# Linux/Mac
less sec_filings/aapl/10-K/*_readable.txt

# Or use the explorer
python explore_filings.py
```

---

## Advanced Usage

### Jupyter Notebook

```python
# Required for Jupyter
import nest_asyncio
nest_asyncio.apply()

# Then use normally
from secedgar import filings, FilingType
from config import Config

my_filings = filings(
    cik_lookup="aapl",
    filing_type=FilingType.FILING_10K,
    **Config.get_network_client_kwargs()
)
```

### Custom Network Settings

```python
from secedgar.client import NetworkClient
from secedgar import filings, FilingType

# Create custom client
client = NetworkClient(
    user_agent="Your Name (your.email@example.com)",
    retry_count=5,
    backoff_factor=1,
    rate_limit=5  # Slower, but safer
)

# Use custom client
my_filings = filings(
    cik_lookup="aapl",
    filing_type=FilingType.FILING_10K,
    client=client
)
```

### Filtering Filings

```python
from datetime import date
from secedgar import filings

# Custom filter function
only_amended = lambda f: f.form_type.endswith('/A')

# Apply filter
daily_filings = filings(
    start_date=date(2024, 1, 15),
    end_date=date(2024, 1, 15),
    entry_filter=only_amended,
    user_agent="Your Name (email)"
)
```

---

## Performance Tips

### 1. Use Date Ranges

```bash
# Instead of downloading everything
python download_filings.py --tickers aapl --type 10-K

# Specify a range
python download_filings.py --tickers aapl --type 10-K --start 2020-01-01
```

### 2. Use Count Limits

```bash
# Limit downloads while testing
python download_filings.py --tickers aapl --type 10-K --count 1
```

### 3. Skip Conversion for Speed

```bash
# Download without parsing (faster)
python download_filings.py --tickers aapl --type 10-K --no-convert

# Parse later
python -c "from download_and_parse import convert_directory_to_readable; \
           convert_directory_to_readable('./sec_filings')"
```

### 4. Batch Multiple Companies

```bash
# More efficient than running separately
python download_filings.py --tickers aapl msft googl amzn --type 10-K --count 1
```

---

## Contributing

This is a fork of [sec-edgar/sec-edgar](https://github.com/sec-edgar/sec-edgar).

### For This Fork

Issues and improvements specific to the enhanced features (CLI, parsing, etc.) can be submitted to this repository.

### For the Original Project

Core functionality improvements should be contributed to the [upstream repository](https://github.com/sec-edgar/sec-edgar).

---

## License

This project is licensed under the **Apache License 2.0** - see the [LICENSE](LICENSE) file for details.

### Credits

**Original Project:**
- Repository: [sec-edgar/sec-edgar](https://github.com/sec-edgar/sec-edgar)
- Author: Rahul Ranjan
- Maintainer: Jack Moody

**This Fork:**
- Enhanced with CLI tools, parsing, and configuration management
- Additional documentation and examples
- iXBRL handling improvements

---

## Resources

### SEC Resources

- [SEC EDGAR Database](https://www.sec.gov/edgar)
- [SEC Fair Access Policy](https://www.sec.gov/os/accessing-edgar-data)
- [Company Tickers JSON](https://www.sec.gov/files/company_tickers.json)

### Documentation

- [Original Documentation](https://sec-edgar.github.io/sec-edgar)
- [SEC Filing Types](https://www.sec.gov/forms)
- [XBRL Information](https://www.sec.gov/structureddata/osd-inline-xbrl.html)

### Support

- Original Project: [GitHub Issues](https://github.com/sec-edgar/sec-edgar/issues)
- This Fork: Submit issues to this repository

---

## Quick Reference Card

### Most Common Commands

```bash
# Annual reports
python download_filings.py -t aapl --type 10-K -c 5

# Quarterly reports
python download_filings.py -t aapl --type 10-Q -c 4

# Current events
python download_filings.py -t tsla --type 8-K -c 10

# Multiple companies
python download_filings.py -t aapl msft googl --type 10-K -c 1

# Explore downloaded
python explore_filings.py

# Get SEC viewer URL
python filing_viewer.py sec_filings/aapl/10-K/0000320193-24-000123.txt
```

### File Locations

| File | Purpose |
|------|---------|
| `.env` | Your configuration |
| `sec_filings/` | Downloaded filings |
| `*_readable.txt` | Human-readable versions |

### Getting Help

```bash
# CLI help
python download_filings.py --help

# Quick start
cat CLI_QUICKSTART.md

# Full examples
cat USAGE_EXAMPLES.md

# API details
cat API_WALKTHROUGH.md
```

---

**Made with ❤️ for financial research and analysis**

*Star this repo if you find it useful!* ⭐
