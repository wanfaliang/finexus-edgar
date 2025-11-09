"""
Download SEC filings and convert them to readable text format.

NOTE: For command-line usage with parameters, use download_filings.py instead!

This file contains example code and helper functions.
For interactive downloads, run: python download_filings.py --help
"""
from datetime import date
from pathlib import Path
from secedgar import filings, FilingType
from config import Config
from filing_parser import FilingParser


def download_and_parse_filings(
    cik_lookup,
    filing_type,
    start_date=None,
    end_date=None,
    count=None,
    save_readable=True
):
    """
    Download filings and optionally convert to readable format.

    Args:
        cik_lookup: Company ticker or CIK
        filing_type: FilingType enum
        start_date: Start date for filings
        end_date: End date for filings
        count: Maximum number of filings
        save_readable: If True, create readable text versions

    Returns:
        List of downloaded file paths
    """
    # Validate config
    Config.validate()

    # Download filings
    print(f"Downloading {filing_type.value} filings for {cik_lookup}...")

    my_filings = filings(
        cik_lookup=cik_lookup,
        filing_type=filing_type,
        start_date=start_date,
        end_date=end_date,
        count=count,
        **Config.get_network_client_kwargs()
    )

    # Save to configured directory
    download_dir = Config.ensure_download_dir()
    my_filings.save(str(download_dir))

    print(f"[OK] Files downloaded to: {download_dir}")

    if save_readable:
        print("\nConverting to readable format...")
        convert_directory_to_readable(download_dir)

    return download_dir


def convert_directory_to_readable(directory: Path):
    """
    Convert all filing files in a directory to readable text.

    Args:
        directory: Directory containing SEC filing files
    """
    directory = Path(directory)
    filing_files = []

    # Find all filing files (non-readable versions)
    for file_path in directory.rglob('*'):
        if file_path.is_file() and not file_path.name.endswith('_readable.txt'):
            # Skip hidden files and metadata
            if not file_path.name.startswith('.'):
                filing_files.append(file_path)

    print(f"Found {len(filing_files)} filing files to convert")

    for idx, filing_path in enumerate(filing_files, 1):
        try:
            print(f"  [{idx}/{len(filing_files)}] Processing {filing_path.name}...", end=' ')

            parser = FilingParser(str(filing_path))
            readable_path = str(filing_path) + "_readable.txt"
            parser.save_readable_text(readable_path)

            print("OK")

        except Exception as e:
            print(f"ERROR: {e}")

    print(f"\nConverted {len(filing_files)} filings to readable format")


def extract_specific_sections(filing_path: str, output_dir: str = None):
    """
    Extract specific sections from a filing (e.g., Item 1A Risk Factors).

    Args:
        filing_path: Path to SEC filing file
        output_dir: Where to save extracted sections (default: same as filing)
    """
    parser = FilingParser(filing_path)
    sections = parser.extract_sections()

    if not sections:
        print("No sections found or unable to parse filing.")
        return

    output_dir = Path(output_dir) if output_dir else Path(filing_path).parent

    print(f"\nExtracting sections from: {Path(filing_path).name}")
    print(f"Found {len(sections)} sections")

    for section_name, content in sections.items():
        safe_name = section_name.replace(' ', '_').replace('/', '_')
        output_file = output_dir / f"{Path(filing_path).name}_{safe_name}.txt"

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"{'=' * 80}\n")
            f.write(f"{section_name.upper()}\n")
            f.write(f"{'=' * 80}\n\n")
            f.write(content)

        print(f"  [OK] Saved: {section_name} -> {output_file.name}")


# Example usage
if __name__ == "__main__":
    print("=" * 80)
    print("SEC FILING DOWNLOAD & PARSE EXAMPLES")
    print("=" * 80)
    print()

    # Example 1: Download and convert recent 10-Q filings (won't duplicate your 10-Ks)
    print("Example 1: Apple 10-Q Quarterly Reports\n")
    download_and_parse_filings(
        cik_lookup="aapl",
        filing_type=FilingType.FILING_10Q,
        start_date=date(2023, 1, 1),  # Broader date range
        count=2,  # Just get 2 recent quarterly filings
        save_readable=True
    )

    print("\n" + "=" * 80 + "\n")

    # Example 2: Download 8-K current reports (different filing type)
    print("Example 2: Tesla 8-K Current Reports\n")
    download_and_parse_filings(
        cik_lookup="tsla",
        filing_type=FilingType.FILING_8K,
        start_date=date(2024, 1, 1),
        count=3,  # Get 3 recent 8-K filings
        save_readable=True
    )

    print("\n" + "=" * 80 + "\n")

    # Example 3: Download multiple companies
    print("Example 3: Multiple Companies - Recent 10-K Filings\n")
    for company in ["msft", "googl"]:
        download_and_parse_filings(
            cik_lookup=company,
            filing_type=FilingType.FILING_10K,
            count=1,  # Just 1 filing each for demo
            save_readable=True
        )
        print()

    print("\n" + "=" * 80)
    print("EXAMPLES COMPLETED!")
    print("=" * 80)
    print("\nCheck the 'sec_filings' directory for:")
    print("  - Original files: Raw SEC filing data (.txt)")
    print("  - *_readable.txt: Human-readable versions")
    print("\nYou can now read the *_readable.txt files in any text editor!")
    print("\nNext steps:")
    print("  - Open any *_readable.txt file in Notepad or VS Code")
    print("  - Or run: python explore_filings.py")
    print("  - Or run: python filing_viewer.py <path-to-filing> for SEC URLs")
