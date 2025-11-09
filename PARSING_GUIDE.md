# SEC Filing Parsing Guide

## The Problem

SEC EDGAR filings are downloaded as complex text files containing:
- SGML/HTML markup
- Multiple embedded documents
- XML/XBRL financial data
- Base64-encoded exhibits
- Metadata headers

These files are designed for regulatory compliance, not human readability.

## The Solution - Parsing Tools

This repository includes 3 parsing tools:

### 1. `filing_parser.py` - Core Parser Library

Parse individual filing files and extract readable content.

**Basic Usage:**

```python
from filing_parser import FilingParser

# Parse a filing
parser = FilingParser('./sec_filings/0000320193/10-K/0000320193-23-000077')

# Get metadata
metadata = parser.get_metadata()
print(metadata['company_name'])  # "APPLE INC"
print(metadata['filing_date'])   # "20231103"

# Get readable text
text = parser.extract_main_document_text()
print(text[:500])  # First 500 characters

# Extract specific sections (10-K only)
sections = parser.extract_sections()
print(sections['Item 1A'])  # Risk Factors

# Save readable version
parser.save_readable_text('apple_10k_readable.txt')
```

**What You Can Do:**

- `get_metadata()` - Get filing info (company, date, CIK, etc.)
- `get_document_types()` - List all documents in the filing
- `get_document(type)` - Get raw content of a specific document
- `extract_html_text(type)` - Get clean text without HTML tags
- `extract_main_document_text()` - Get the main filing as readable text
- `extract_sections()` - Extract Item 1, 1A, 7, 8, 9A from 10-K filings
- `save_readable_text(path)` - Save a human-readable version
- `print_summary()` - Print filing summary to console

### 2. `download_and_parse.py` - Download & Auto-Convert

Download filings and automatically convert to readable format.

**Usage:**

```python
from download_and_parse import download_and_parse_filings
from secedgar import FilingType
from datetime import date

# Download Apple's 10-K and auto-convert to readable
download_and_parse_filings(
    cik_lookup="aapl",
    filing_type=FilingType.FILING_10K,
    start_date=date(2022, 1, 1),
    count=3,
    save_readable=True  # Creates *_readable.txt files
)
```

**Or run as script:**

```bash
python download_and_parse.py
```

This will:
1. Download filings to `./sec_filings/`
2. Create `*_readable.txt` versions automatically
3. Show progress for each file

### 3. `explore_filings.py` - Interactive Explorer

Browse and explore downloaded filings interactively.

**Usage:**

```bash
python explore_filings.py
```

**Features:**

- Lists all downloaded filings organized by company
- View metadata for any filing
- Extract and view specific documents
- Extract sections (Item 1, 1A, 7, etc.)
- Preview text content
- Interactive menu-driven interface

**Example Session:**

```
SEC FILING EXPLORER
================================================================================

Found 15 downloaded filings:

[1] CIK 0000320193: 10 filings
[2] CIK 0000789019: 5 filings

Select a company to explore (number) or 'q' to quit: 1

Filings for CIK 0000320193:

  [1] 10-K/0000320193-23-000077
  [2] 10-K/0000320193-22-000108
  [3] 10-Q/0000320193-23-000064

Select a filing to explore (number) or 'q' to quit: 1

FILING EXPLORER
================================================================================

METADATA:
--------------------------------------------------------------------------------
  Company Name: APPLE INC
  Filing Type: 10-K
  Filing Date: 20231103
  CIK: 0000320193

Options:
  [1-9] - View document by number
  [s]   - Extract sections (Item 1, 1A, 7, etc.)
  [t]   - View full readable text
  [m]   - View metadata again
  [q]   - Quit

Your choice: s

Extracting sections...
```

## What the Readable Output Looks Like

### Original SEC Filing (Complex)
```html
<SEC-DOCUMENT>0000320193-23-000077.txt : 20231103
<SEC-HEADER>0000320193-23-000077.hdr.sgml : 20231103
<ACCEPTANCE-DATETIME>20231103063558
ACCESSION NUMBER:		0000320193-23-000077
...
<DOCUMENT>
<TYPE>10-K
<SEQUENCE>1
<FILENAME>aapl-20230930.htm
<DESCRIPTION>FORM 10-K
<TEXT>
<html><head><title>APPLE INC</title></head>
<body><table><tr><td>...
```

### Readable Version
```
================================================================================
SEC FILING SUMMARY
================================================================================

ACCESSION NUMBER: 0000320193-23-000077
FILING TYPE: 10-K
FILING DATE: 20231103
COMPANY NAME: APPLE INC
CIK: 0000320193
FISCAL YEAR END: 0930

================================================================================
DOCUMENT TYPES IN THIS FILING
================================================================================

  - 10-K
  - EX-10.1
  - EX-21.1
  - EX-23.1
  - EX-31.1
  - EX-31.2

================================================================================
MAIN DOCUMENT TEXT
================================================================================

UNITED STATES SECURITIES AND EXCHANGE COMMISSION
Washington, D.C. 20549

FORM 10-K

(Mark One)
☒ ANNUAL REPORT PURSUANT TO SECTION 13 OR 15(d) OF THE SECURITIES EXCHANGE ACT OF 1934

For the fiscal year ended September 30, 2023

APPLE INC.
(Exact name of Registrant as specified in its charter)

California
(State or other jurisdiction of incorporation or organization)

[Clean, readable text continues...]
```

## Common Use Cases

### 1. Read a Single Filing

```python
from filing_parser import FilingParser

parser = FilingParser('path/to/filing.txt')
parser.print_summary()
parser.save_readable_text('readable_output.txt')
```

### 2. Extract Risk Factors from 10-K

```python
parser = FilingParser('path/to/10k.txt')
sections = parser.extract_sections()

if 'Item 1A' in sections:
    with open('risk_factors.txt', 'w') as f:
        f.write(sections['Item 1A'])
```

### 3. Batch Convert All Downloaded Filings

```python
from download_and_parse import convert_directory_to_readable

convert_directory_to_readable('./sec_filings')
```

### 4. Download and Parse in One Step

```python
from download_and_parse import download_and_parse_filings
from secedgar import FilingType
from datetime import date

# Get Tesla's 8-K filings and convert to readable
download_and_parse_filings(
    cik_lookup="tsla",
    filing_type=FilingType.FILING_8K,
    start_date=date(2023, 1, 1),
    save_readable=True
)
```

## Output File Structure

After downloading and parsing:

```
sec_filings/
├── 0000320193/                    # Apple
│   ├── 10-K/
│   │   ├── 0000320193-23-000077                      # Original
│   │   ├── 0000320193-23-000077_readable.txt         # Readable
│   │   ├── 0000320193-22-000108                      # Original
│   │   └── 0000320193-22-000108_readable.txt         # Readable
│   └── 10-Q/
│       ├── 0000320193-23-000064
│       └── 0000320193-23-000064_readable.txt
└── 0000789019/                    # Microsoft
    └── 10-K/
        ├── 0000789019-23-000094
        └── 0000789019-23-000094_readable.txt
```

## Tips for Working with Filings

1. **Always create readable versions** - Set `save_readable=True` when downloading
2. **Check metadata first** - Use `parser.print_summary()` to understand the filing
3. **Extract sections for analysis** - Use `extract_sections()` for 10-K filings
4. **Use the explorer** - Run `explore_filings.py` to browse interactively
5. **Start small** - Use `count=1` when testing to avoid downloading too much

## Limitations

- Section extraction works best for 10-K and 10-Q filings
- Some filings may have non-standard formatting
- XBRL financial data is not parsed (use dedicated XBRL libraries for that)
- Exhibits (especially PDFs) are not extracted
- Very old filings may have different formats

## Next Steps

For more advanced financial data extraction:
- Use `python-edgar` or `edgar-parser` for XBRL parsing
- Use `pandas` to extract and analyze financial tables
- Use `pdfplumber` or `PyPDF2` for exhibit PDFs

## Questions?

See the main README.rst for general usage, or SETUP.md for installation instructions.
