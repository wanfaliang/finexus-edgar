# SEC EDGAR Downloader - Usage Examples

## Quick Start

### Basic Download
```bash
# Download latest 5 Apple 10-K filings
python download_filings.py --tickers aapl --type 10-K --count 5
```

## Common Use Cases

### 1. Download Annual Reports (10-K)

```bash
# Single company
python download_filings.py --tickers aapl --type 10-K --count 3

# Multiple companies
python download_filings.py --tickers aapl msft googl nvda --type 10-K --count 2

# With date range
python download_filings.py --tickers tsla --type 10-K --start 2020-01-01 --end 2023-12-31
```

### 2. Download Quarterly Reports (10-Q)

```bash
# Recent quarterly reports
python download_filings.py --tickers meta --type 10-Q --count 4

# All 2024 quarterly reports
python download_filings.py --tickers amzn --type 10-Q --start 2024-01-01 --end 2024-12-31
```

### 3. Download Current Reports (8-K)

```bash
# Recent major events
python download_filings.py --tickers tsla --type 8-K --count 10

# Events from specific period
python download_filings.py --tickers nvda --type 8-K --start 2024-01-01
```

### 4. Download Multiple Filing Types

```bash
# Download all filing types (no --type specified)
python download_filings.py --tickers aapl --count 20

# This gets 10-K, 10-Q, 8-K, and everything else
```

### 5. Insider Trading Reports (Form 4)

```bash
# Download Form 4 filings
python download_filings.py --tickers aapl --type 4 --count 50
```

### 6. Institutional Holdings (13F)

```bash
# Download 13F-HR filings
python download_filings.py --tickers 0001067983 --type 13F --count 10
# Note: Use CIK for institutional filers
```

### 7. IPO Registrations (S-1)

```bash
# Download S-1 filings
python download_filings.py --tickers rivn --type S-1 --count 5
```

### 8. Proxy Statements (DEF 14A)

```bash
# Download proxy statements
python download_filings.py --tickers aapl --type DEF14A --count 3
```

## Advanced Options

### Custom Output Directory

```bash
# Save to specific folder
python download_filings.py --tickers aapl --type 10-K --output ./my_research/apple
```

### Skip Conversion (Faster Downloads)

```bash
# Download without creating readable versions
python download_filings.py --tickers msft --type 10-Q --count 5 --no-convert

# Manually convert later
python -c "from download_and_parse import convert_directory_to_readable; convert_directory_to_readable('./sec_filings')"
```

### Multiple Companies at Once

```bash
# Download same filing type for many companies
python download_filings.py \
  --tickers aapl msft googl amzn meta tsla nvda \
  --type 10-K \
  --count 1
```

### Date Range Examples

```bash
# Last year only
python download_filings.py --tickers aapl --type 10-Q \
  --start 2024-01-01 --end 2024-12-31

# Since specific date
python download_filings.py --tickers tsla --type 8-K --start 2023-06-01

# Everything up to specific date
python download_filings.py --tickers msft --type 10-K --end 2022-12-31
```

## Batch Processing

### Download for Portfolio Companies

Create a file `companies.txt`:
```
aapl
msft
googl
amzn
meta
tsla
nvda
```

Then use bash:
```bash
# Bash
while read ticker; do
  python download_filings.py --tickers "$ticker" --type 10-K --count 1
done < companies.txt

# PowerShell
Get-Content companies.txt | ForEach-Object {
  python download_filings.py --tickers $_ --type 10-K --count 1
}
```

### Download Multiple Filing Types

```bash
# Download all major filing types for a company
for type in 10-K 10-Q 8-K DEF14A; do
  python download_filings.py --tickers aapl --type $type --count 5
done
```

## Parameter Reference

| Parameter | Short | Description | Example |
|-----------|-------|-------------|---------|
| `--tickers` | `-t` | Company ticker(s) or CIK(s) | `--tickers aapl msft` |
| `--type` | | Filing type | `--type 10-K` |
| `--start` | | Start date (YYYY-MM-DD) | `--start 2023-01-01` |
| `--end` | | End date (YYYY-MM-DD) | `--end 2024-12-31` |
| `--count` | `-c` | Max filings per ticker | `--count 5` |
| `--no-convert` | | Skip readable conversion | `--no-convert` |
| `--output` | `-o` | Output directory | `--output ./data` |

## Common Filing Types

| Type | Description | Use Case |
|------|-------------|----------|
| **10-K** | Annual report | Full year financials, comprehensive |
| **10-Q** | Quarterly report | Quarterly financials, updates |
| **8-K** | Current report | Major events, M&A, earnings |
| **DEF14A** | Proxy statement | Shareholder voting, executive comp |
| **S-1** | IPO registration | New public companies |
| **S-3** | Shelf registration | Offering new securities |
| **4** | Insider trading | Executives buying/selling |
| **13F** | Institutional holdings | What funds own (quarterly) |
| **SC 13D** | Beneficial ownership | 5%+ ownership disclosure |
| **SC 13G** | Passive ownership | 5%+ passive ownership |

## Tips

### 1. Start Small
```bash
# Test with count=1 first
python download_filings.py --tickers aapl --type 10-K --count 1

# Then scale up
python download_filings.py --tickers aapl --type 10-K --count 10
```

### 2. Use Date Ranges to Avoid Duplicates
```bash
# If you already have 2023 filings, start from 2024
python download_filings.py --tickers aapl --type 10-Q --start 2024-01-01
```

### 3. Check Output First
```bash
# Files are saved to sec_filings/ by default
ls sec_filings/

# Look for readable versions
ls sec_filings/aapl/10-K/*_readable.txt
```

### 4. Read the Files
```bash
# Windows
notepad "sec_filings\aapl\10-K\0000320193-24-000123.txt_readable.txt"

# Linux/Mac
less sec_filings/aapl/10-K/0000320193-24-000123.txt_readable.txt

# Or use the explorer
python explore_filings.py
```

## Troubleshooting

### "No filings found"
- Check ticker spelling: `aapl` not `AAPL`
- Try wider date range: `--start 2020-01-01`
- Verify filing type exists for that company

### "Rate limit error"
- Wait 10 minutes
- The tool respects SEC's 10 req/sec limit automatically

### "Configuration error"
- Update `.env` with your name and email
- Check `config.py` settings

### Unicode errors on Windows
- Already fixed in the code!
- All special characters replaced with [OK]

## See Also

- `SETUP.md` - Installation and configuration
- `PARSING_GUIDE.md` - How to parse downloaded files
- `IXBRL_GUIDE.md` - Understanding modern XBRL filings
- `explore_filings.py` - Interactive file browser
- `filing_viewer.py` - Get SEC online viewer URLs
