# CLI Quick Start Guide

## New Flexible CLI Tool: `download_filings.py`

You now have a **command-line tool** that accepts parameters! No more editing Python files.

## Installation

```bash
# Already done if you followed SETUP.md
pip install -e .
```

## Basic Usage

```bash
python download_filings.py --tickers <TICKER> --type <TYPE> --count <NUM>
```

## Quick Examples

### Example 1: Download Annual Reports
```bash
python download_filings.py --tickers aapl --type 10-K --count 5
```
Downloads Apple's last 5 annual reports.

### Example 2: Multiple Companies
```bash
python download_filings.py --tickers aapl msft googl --type 10-Q --count 2
```
Downloads last 2 quarterly reports for Apple, Microsoft, and Google.

### Example 3: With Date Range
```bash
python download_filings.py --tickers tsla --type 8-K --start 2024-01-01 --end 2024-12-31
```
Downloads all Tesla 8-K filings from 2024.

### Example 4: All Filing Types
```bash
python download_filings.py --tickers nvda --count 10
```
Downloads last 10 filings of any type for NVIDIA.

## All Parameters

| Parameter | Required | Description | Example |
|-----------|----------|-------------|---------|
| `--tickers` or `-t` | ✅ Yes | Company ticker(s) | `--tickers aapl msft` |
| `--type` | ❌ No | Filing type | `--type 10-K` |
| `--start` | ❌ No | Start date | `--start 2023-01-01` |
| `--end` | ❌ No | End date | `--end 2024-12-31` |
| `--count` or `-c` | ❌ No | Max filings | `--count 5` |
| `--no-convert` | ❌ No | Skip conversion | `--no-convert` |
| `--output` or `-o` | ❌ No | Output folder | `--output ./data` |

## Common Filing Types

- `10-K` - Annual report (most comprehensive)
- `10-Q` - Quarterly report
- `8-K` - Current events (earnings, M&A, etc.)
- `DEF14A` - Proxy statement
- `S-1` - IPO registration
- `4` - Insider trading

## What Happens?

1. **Downloads** raw filing files from SEC
2. **Converts** to readable text (unless you use `--no-convert`)
3. **Saves** to `./sec_filings/` (or your `--output` folder)

## Output Structure

```
sec_filings/
├── aapl/
│   ├── 10-K/
│   │   ├── 0000320193-24-000123.txt              # Raw filing
│   │   └── 0000320193-24-000123.txt_readable.txt # Human-readable
│   └── 10-Q/
│       └── ...
└── msft/
    └── 10-K/
        └── ...
```

## Read the Files

### Option 1: Text Editor
```bash
notepad "sec_filings\aapl\10-K\*_readable.txt"
```

### Option 2: Interactive Explorer
```bash
python explore_filings.py
```

### Option 3: SEC Online Viewer
```bash
python filing_viewer.py "sec_filings\aapl\10-K\0000320193-24-000123.txt"
# Gives you URL to view on SEC's website
```

## Tips

### 1. Start Small
Always test with `--count 1` first:
```bash
python download_filings.py --tickers aapl --type 10-K --count 1
```

### 2. Use Help
Get all options:
```bash
python download_filings.py --help
```

### 3. Multiple Companies
Space-separated:
```bash
python download_filings.py --tickers aapl msft googl amzn meta --type 10-K --count 1
```

### 4. Skip Conversion for Speed
If you just want raw files:
```bash
python download_filings.py --tickers aapl --type 10-Q --count 5 --no-convert
```

## Comparison: Old vs New

### Old Way (download_and_parse.py)
```python
# Edit the file
cik_lookup="aapl",  # Change ticker here
filing_type=FilingType.FILING_10K,  # Change type here
count=5,  # Change count here

# Run it
python download_and_parse.py
```

### New Way (download_filings.py) ✨
```bash
# Just run with parameters!
python download_filings.py --tickers aapl --type 10-K --count 5
```

## Common Commands Reference

```bash
# Annual reports for one company
python download_filings.py -t aapl --type 10-K -c 5

# Quarterly reports for multiple companies
python download_filings.py -t aapl msft googl --type 10-Q -c 3

# All 2024 8-K filings
python download_filings.py -t tsla --type 8-K --start 2024-01-01 --end 2024-12-31

# Latest filings (any type)
python download_filings.py -t nvda -c 10

# Save to custom folder
python download_filings.py -t meta --type 10-Q -c 2 -o ./my_research

# Fast download (no conversion)
python download_filings.py -t amzn --type 10-K -c 3 --no-convert
```

## Need More Help?

- Full examples: `USAGE_EXAMPLES.md`
- Setup guide: `SETUP.md`
- Parsing guide: `PARSING_GUIDE.md`
- iXBRL info: `IXBRL_GUIDE.md`

## Still Have the Old Script?

Yes! `download_and_parse.py` still works and has examples inside.
But `download_filings.py` is more flexible for everyday use.
