# Setup Guide for SEC-EDGAR Configuration

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages including `python-dotenv` for configuration management.

### 2. Configure Your Settings

Edit the `.env` file and update with your information:

```bash
# Required settings
USER_NAME=John Doe
USER_EMAIL=john.doe@example.com

# Optional settings (defaults shown)
DOWNLOAD_DIR=./sec_filings
RETRY_COUNT=3
BATCH_SIZE=10
BACKOFF_FACTOR=0
RATE_LIMIT=10
```

**Important**:
- `USER_NAME` and `USER_EMAIL` are **required** by the SEC for their fair access policy
- `RATE_LIMIT` must be ≤ 10 to avoid temporary IP bans

### 3. Run the Example

```bash
python example_download.py
```

This will show you various examples without actually downloading files. Uncomment the `.save()` lines to start downloading.

## Configuration Files

### `.env`
Contains your personal settings. **DO NOT commit this file to git** (already in `.gitignore`).

### `.env.example`
Template file showing all available configuration options. Safe to commit.

### `config.py`
Python module that loads and validates settings from `.env`. Import and use in your scripts.

## Usage Examples

### Basic Usage with Config

```python
from datetime import date
from secedgar import filings, FilingType
from config import get_user_agent, get_download_dir

# Download Apple's 10-K filings
my_filings = filings(
    cik_lookup="aapl",
    filing_type=FilingType.FILING_10K,
    start_date=date(2020, 1, 1),
    user_agent=get_user_agent()  # Loaded from .env
)

# Save to configured directory
my_filings.save(str(get_download_dir()))
```

### Using All Config Settings

```python
from secedgar import filings, FilingType
from config import Config

# Use all network client settings from config
my_filings = filings(
    cik_lookup="msft",
    filing_type=FilingType.FILING_10Q,
    **Config.get_network_client_kwargs()  # Includes user_agent, retry_count, etc.
)

my_filings.save(str(Config.ensure_download_dir()))
```

### Validate Configuration

```python
from config import Config

# Check if configuration is valid
try:
    Config.validate()
    Config.print_config()
except ValueError as e:
    print(f"Configuration error: {e}")
```

## Configuration Options Explained

### Required Settings

- **USER_NAME**: Your name (for SEC user agent)
- **USER_EMAIL**: Your email address (for SEC user agent)

### Optional Settings

- **DOWNLOAD_DIR**: Where to save downloaded filings (default: `./sec_filings`)
- **RETRY_COUNT**: Number of retry attempts for failed requests (default: `3`)
- **BATCH_SIZE**: Number of results per page (default: `10`)
- **BACKOFF_FACTOR**: Exponential backoff multiplier for retries (default: `0`)
  - Set to `1` or higher if you experience frequent 429 (rate limit) errors
- **RATE_LIMIT**: Maximum requests per second (default: `10`, max: `10`)
  - **Important**: SEC will temporarily ban your IP if you exceed 10 requests/second

## Troubleshooting

### "Please configure USER_NAME and USER_EMAIL"
You need to edit `.env` and replace the placeholder values with your actual name and email.

### "python-dotenv not installed"
Run: `pip install python-dotenv`

### 429 Errors (Rate Limit)
- Reduce `RATE_LIMIT` to 5 or lower
- Increase `BACKOFF_FACTOR` to 1 or 2
- Wait 10 minutes if your IP has been temporarily banned

### Import Error: No module named 'config'
Make sure you're running your script from the `sec-edgar` directory, or add the directory to your Python path.

## For Jupyter Notebook Users

If using Jupyter notebooks, add this at the start of your notebook:

```python
import nest_asyncio
nest_asyncio.apply()

# Then use config as normal
from config import Config
Config.validate()
```

## File Organization

Downloaded filings are organized as:
```
sec_filings/
├── 0000320193/           # CIK (Apple)
│   ├── 10-K/
│   │   ├── 0000320193-20-000096
│   │   └── 0000320193-21-000105
│   └── 10-Q/
│       ├── 0000320193-20-000052
│       └── 0000320193-20-000062
└── 0000789019/           # CIK (Microsoft)
    └── 10-Q/
        └── ...
```

## Best Practices

1. **Always use the configured user agent** - It's required by SEC
2. **Keep rate limit at or below 10** - Respects SEC fair access policy
3. **Use specific date ranges** - Reduces unnecessary downloads
4. **Filter by filing type** - Download only what you need
5. **Test with small counts first** - Use `count=5` to test before bulk downloads

## References

- [SEC Fair Access Policy](https://www.sec.gov/os/accessing-edgar-data)
- [sec-edgar Documentation](https://sec-edgar.github.io/sec-edgar)
- [SEC EDGAR Database](https://www.sec.gov/edgar)
