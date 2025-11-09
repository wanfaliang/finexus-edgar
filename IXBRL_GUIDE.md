# Understanding iXBRL Filings (Modern SEC Filings)

## What You're Seeing

When you see output like this:
```
aapl-20250927false2025FY0000320193P1YP1YP1YP1Yhttp://fasb.org/us-gaap/2025#LongTermDebtNoncurrent
```

This is **inline XBRL (iXBRL)** data - a format mandated by the SEC since 2019 for structured financial reporting.

## What is iXBRL?

**iXBRL = inline eXtensible Business Reporting Language**

It's a format that:
- Embeds structured financial data in HTML documents
- Makes data machine-readable for automated analysis
- Includes taxonomy tags (those `us-gaap:` and `http://fasb.org/` URLs)
- Is designed for regulators and computers, not humans

## The Problem

iXBRL filings contain:
1. **Readable content** - The actual 10-K/10-Q text you want to read
2. **XBRL tags** - Structured data tags wrapping every financial number
3. **Metadata** - Namespace declarations, contexts, units

When you parse these files, you might get the tags instead of the readable content.

## Solutions

### Solution 1: Use SEC's Online Viewer (Recommended)

The SEC provides a rendered version that strips out all the XBRL metadata.

**Using the explorer:**
```bash
python explore_filings.py
# Select a filing
# Choose option [v] - Get SEC online viewer URL
```

**Or programmatically:**
```python
from filing_viewer import view_filing

view_filing('./sec_filings/0000320193/10-K/0000320193-23-000077')
```

This gives you a URL like:
```
https://www.sec.gov/cgi-bin/viewer?action=view&cik=0000320193&
accession_number=0000320193-23-000077&xbrl_type=v
```

Open this in your browser to see the **clean, readable version**.

### Solution 2: Use the Updated Parser

The improved parser now detects iXBRL and attempts to extract readable content:

```python
from filing_parser import FilingParser

parser = FilingParser('./path/to/ixbrl/filing')
text = parser.extract_main_document_text()  # Should now filter XBRL
print(text)
```

The parser will:
- Detect iXBRL documents automatically
- Remove XBRL metadata tags
- Filter out namespace declarations
- Extract visible content only

### Solution 3: Download from SEC's Viewer

You can also download the rendered HTML directly from SEC:

```python
import requests
from filing_viewer import FilingViewer

# Get the viewer URL
accession = "0000320193-23-000077"
url = FilingViewer.get_sec_viewer_url(accession)

# Download rendered version
response = requests.get(url)
with open('readable_filing.html', 'wb') as f:
    f.write(response.content)
```

## When to Use Each Approach

### Use SEC Viewer When:
- ✅ You want to read the filing like a human document
- ✅ You need the official rendered version
- ✅ You're dealing with modern filings (2019+)
- ✅ You want to see it exactly as SEC presents it

### Use Parser When:
- ✅ You need to extract specific sections programmatically
- ✅ You're processing many filings in batch
- ✅ You need offline access
- ✅ You want to search/analyze text

### Use Raw Files When:
- ✅ You need structured financial data
- ✅ You're building XBRL parsers
- ✅ You need to extract exhibits
- ✅ You're doing advanced data extraction

## Identifying iXBRL Filings

**iXBRL filings have:**
- Filing dates 2019 or later (SEC mandate)
- Namespace declarations like `xmlns:ix=` in the file
- Tags like `<ix:nonfraction>` or `<ix:nonnumeric>`
- URLs like `http://www.xbrl.org/` in content

**Old-style HTML filings:**
- Filing dates before 2019
- Plain HTML with `<table>` and `<td>` tags
- No XBRL namespaces
- Easier to parse with basic HTML parsers

## Example Workflow

### For Reading Modern Filings:

```python
# 1. Download the filing
from download_and_parse import download_and_parse_filings
from secedgar import FilingType
from datetime import date

download_and_parse_filings(
    cik_lookup="aapl",
    filing_type=FilingType.FILING_10K,
    start_date=date(2023, 1, 1),
    count=1
)

# 2. Get the viewer URL
from filing_viewer import view_filing

view_filing('./sec_filings/0000320193/10-K/0000320193-23-000077')

# Output:
# 📄 View Rendered Filing (Most Readable):
#    https://www.sec.gov/cgi-bin/viewer?action=view&cik=0000320193&...

# 3. Open that URL in your browser - much more readable!
```

### For Extracting Data Programmatically:

```python
from filing_parser import FilingParser

# Parser now handles iXBRL automatically
parser = FilingParser('./path/to/ixbrl/filing.txt')

# Get clean text (XBRL filtered)
clean_text = parser.extract_main_document_text()

# Save readable version
parser.save_readable_text('readable_output.txt')
```

## Financial Data Extraction

If you need structured financial data (not just reading), use specialized XBRL libraries:

```python
# Install: pip install python-xbrl
from xbrl import XBRLParser

# Parse XBRL financial data
xbrl_parser = XBRLParser()
xbrl = xbrl_parser.parse_file('filing.txt')

# Get financial facts
for fact in xbrl.facts:
    print(f"{fact.concept}: {fact.value} {fact.unit}")
```

Popular XBRL libraries:
- `python-xbrl` - Basic XBRL parsing
- `arelle` - Professional-grade XBRL processor
- `sec-api` - Commercial API for SEC data

## Quick Reference

| Task | Tool | Command |
|------|------|---------|
| Read a filing (human) | SEC Viewer | `python filing_viewer.py <file>` |
| Extract text (code) | Parser | `FilingParser(file).extract_main_document_text()` |
| Browse filings | Explorer | `python explore_filings.py` |
| Get viewer URL | Option [v] | In explorer, select filing, press 'v' |
| Financial data | XBRL library | Use `python-xbrl` or `arelle` |

## Why This Matters

The SEC requires iXBRL because:
- Enables automated data validation
- Standardizes financial reporting
- Allows cross-company comparisons
- Improves data quality

But it makes human reading harder. Use the SEC viewer or updated parser to handle this!

## Still Getting XBRL Noise?

If the parser still shows XBRL tags:

1. **Try the SEC viewer first** - Most reliable
2. **Save and inspect** the `_readable.txt` file
3. **Check the filing date** - Very old filings may have different formats
4. **Look for the HTM file** - Some filings have a separate .htm document

Example of finding .htm files:
```python
parser = FilingParser(filing_path)
doc_types = parser.get_document_types()

# Look for .htm documents
for doc in doc_types:
    if doc.endswith('.htm') or doc.endswith('.html'):
        print(f"Found HTML document: {doc}")
        text = parser.extract_html_text(doc)
```

## Need Help?

- Check `PARSING_GUIDE.md` for general parsing help
- See `example_download.py` for download examples
- Use `explore_filings.py` to browse your downloads interactively
