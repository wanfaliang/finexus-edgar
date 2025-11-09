#!/usr/bin/env python
"""
Download SEC filings with command-line parameters.

Examples:
    # Download Apple 10-K filings
    python download_filings.py --tickers aapl --type 10-K --count 5

    # Download multiple companies
    python download_filings.py --tickers aapl msft googl --type 10-Q --count 2

    # Specify date range
    python download_filings.py --tickers tsla --type 8-K --start 2024-01-01 --end 2024-12-31

    # Download without converting to readable
    python download_filings.py --tickers nvda --type 10-K --no-convert
"""
import argparse
import sys
from datetime import date, datetime
from pathlib import Path

from secedgar import filings, FilingType
from config import Config
from download_and_parse import convert_directory_to_readable
from filing_parser import FilingParser


def parse_date(date_string):
    """Parse date string in YYYY-MM-DD format."""
    if not date_string:
        return None
    try:
        return datetime.strptime(date_string, '%Y-%m-%d').date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid date format: {date_string}. Use YYYY-MM-DD")


def get_filing_type(type_string):
    """Convert string to FilingType enum."""
    if not type_string:
        return None

    # Try to match the filing type
    type_upper = type_string.upper().replace('-', '').replace('/', '')

    # Common mappings
    type_map = {
        '10K': FilingType.FILING_10K,
        '10Q': FilingType.FILING_10Q,
        '8K': FilingType.FILING_8K,
        '20F': FilingType.FILING_20F,
        'DEF14A': FilingType.FILING_DEF14A,
        '13F': FilingType.FILING_13FHR,
        'S1': FilingType.FILING_S1,
        'S3': FilingType.FILING_S3,
        'S4': FilingType.FILING_S4,
        '4': FilingType.FILING_4,
        '3': FilingType.FILING_3,
        'SC13D': FilingType.FILING_SC13D,
        'SC13G': FilingType.FILING_SC13G,
    }

    if type_upper in type_map:
        return type_map[type_upper]

    # Try to construct the enum name
    try:
        enum_name = f'FILING_{type_upper}'
        return FilingType[enum_name]
    except KeyError:
        print(f"Error: Unknown filing type '{type_string}'")
        print("\nCommon filing types:")
        print("  10-K    Annual report")
        print("  10-Q    Quarterly report")
        print("  8-K     Current report")
        print("  DEF14A  Proxy statement")
        print("  13F     Institutional holdings (use 13F-HR)")
        print("  S-1     IPO registration")
        print("  4       Insider trading")
        sys.exit(1)


def download_filings_cli(
    tickers,
    filing_type=None,
    start_date=None,
    end_date=None,
    count=None,
    convert=True,
    output_dir=None
):
    """
    Download filings with CLI parameters.

    Args:
        tickers: List of ticker symbols or CIKs
        filing_type: FilingType enum
        start_date: Start date for filings
        end_date: End date for filings
        count: Maximum number of filings per ticker
        convert: Whether to convert to readable format
        output_dir: Output directory (default: from config)
    """
    # Validate config
    try:
        Config.validate()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        print("\nPlease update your .env file with your name and email.")
        sys.exit(1)

    # Set output directory
    if output_dir:
        download_dir = Path(output_dir)
        download_dir.mkdir(parents=True, exist_ok=True)
    else:
        download_dir = Config.ensure_download_dir()

    print("=" * 80)
    print("SEC FILING DOWNLOAD")
    print("=" * 80)
    print(f"Tickers: {', '.join(tickers)}")
    print(f"Filing Type: {filing_type.value if filing_type else 'All types'}")
    if start_date:
        print(f"Start Date: {start_date}")
    if end_date:
        print(f"End Date: {end_date}")
    if count:
        print(f"Count: {count} per ticker")
    print(f"Output Directory: {download_dir}")
    print(f"Convert to Readable: {convert}")
    print("=" * 80)
    print()

    # Download for each ticker
    for ticker in tickers:
        print(f"Downloading {filing_type.value if filing_type else 'all'} filings for {ticker.upper()}...")

        try:
            my_filings = filings(
                cik_lookup=ticker,
                filing_type=filing_type,
                start_date=start_date,
                end_date=end_date,
                count=count,
                **Config.get_network_client_kwargs()
            )

            my_filings.save(str(download_dir))
            print(f"[OK] Downloaded to: {download_dir}\n")

        except Exception as e:
            print(f"[ERROR] Failed to download {ticker}: {e}\n")
            continue

    if convert:
        print("\n" + "=" * 80)
        print("Converting to readable format...")
        print("=" * 80)
        convert_directory_to_readable(download_dir)

    print("\n" + "=" * 80)
    print("DOWNLOAD COMPLETE!")
    print("=" * 80)
    print(f"\nFiles saved to: {download_dir}")
    if convert:
        print("\nReadable versions: *_readable.txt files")
    print("\nNext steps:")
    print(f"  - Browse files: ls {download_dir}")
    print("  - Explore interactively: python explore_filings.py")
    print("  - Get SEC URLs: python filing_viewer.py <path-to-filing>")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Download SEC filings from EDGAR database',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download Apple 10-K filings
  python download_filings.py --tickers aapl --type 10-K --count 5

  # Download multiple companies' quarterly reports
  python download_filings.py --tickers aapl msft googl --type 10-Q --count 2

  # Download with date range
  python download_filings.py --tickers tsla --type 8-K --start 2024-01-01 --end 2024-12-31

  # Download all filing types for a company
  python download_filings.py --tickers nvda --count 10

  # Download without converting to readable
  python download_filings.py --tickers amzn --type 10-K --no-convert

  # Specify custom output directory
  python download_filings.py --tickers meta --type 10-Q --output ./my_filings

Common Filing Types:
  10-K      Annual report
  10-Q      Quarterly report
  8-K       Current report (major events)
  DEF14A    Proxy statement
  S-1       IPO registration
  4         Insider trading
  13F       Institutional holdings (use: 13F-HR)
        """
    )

    parser.add_argument(
        '--tickers', '-t',
        nargs='+',
        required=True,
        help='One or more ticker symbols or CIK numbers (e.g., aapl msft googl)'
    )

    parser.add_argument(
        '--type',
        type=str,
        help='Filing type (e.g., 10-K, 10-Q, 8-K). If omitted, downloads all types.'
    )

    parser.add_argument(
        '--start',
        type=str,
        help='Start date in YYYY-MM-DD format (e.g., 2023-01-01)'
    )

    parser.add_argument(
        '--end',
        type=str,
        help='End date in YYYY-MM-DD format (e.g., 2024-12-31). Default: today'
    )

    parser.add_argument(
        '--count', '-c',
        type=int,
        help='Maximum number of filings to download per ticker'
    )

    parser.add_argument(
        '--no-convert',
        action='store_true',
        help='Skip conversion to readable format (faster, but files harder to read)'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output directory (default: ./sec_filings from config)'
    )

    args = parser.parse_args()

    # Parse arguments
    tickers = [t.lower() for t in args.tickers]
    filing_type = get_filing_type(args.type) if args.type else None
    start_date = parse_date(args.start) if args.start else None
    end_date = parse_date(args.end) if args.end else None
    count = args.count
    convert = not args.no_convert
    output_dir = args.output

    # Download filings
    download_filings_cli(
        tickers=tickers,
        filing_type=filing_type,
        start_date=start_date,
        end_date=end_date,
        count=count,
        convert=convert,
        output_dir=output_dir
    )


if __name__ == "__main__":
    main()
