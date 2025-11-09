"""
Interactive tool to explore downloaded SEC filings.
"""
from pathlib import Path
from filing_parser import FilingParser
from filing_viewer import FilingViewer
from config import Config


def list_downloaded_filings(base_dir=None):
    """
    List all downloaded filings in the download directory.

    Args:
        base_dir: Base directory to search (default: from config)

    Returns:
        List of filing file paths
    """
    if base_dir is None:
        base_dir = Config.DOWNLOAD_DIR

    base_path = Path(base_dir)

    if not base_path.exists():
        print(f"Download directory does not exist: {base_dir}")
        return []

    filings = []
    for file_path in base_path.rglob('*'):
        # Skip readable versions and hidden files
        if (file_path.is_file() and
            not file_path.name.endswith('_readable.txt') and
            not file_path.name.startswith('.')):
            filings.append(file_path)

    return sorted(filings)


def explore_filing_interactive(filing_path: str):
    """
    Interactively explore a filing file.

    Args:
        filing_path: Path to filing file
    """
    parser = FilingParser(filing_path)

    print("\n" + "=" * 80)
    print("FILING EXPLORER")
    print("=" * 80)
    print()

    # Show metadata
    print("METADATA:")
    print("-" * 80)
    for key, value in parser.get_metadata().items():
        print(f"  {key.replace('_', ' ').title()}: {value}")

    print()
    print("AVAILABLE DOCUMENTS:")
    print("-" * 80)
    doc_types = parser.get_document_types()
    for idx, doc_type in enumerate(doc_types, 1):
        print(f"  [{idx}] {doc_type}")

    print()
    print("=" * 80)
    print()

    # Interactive menu
    while True:
        print("\nOptions:")
        print("  [1-9] - View document by number")
        print("  [s]   - Extract sections (Item 1, 1A, 7, etc.)")
        print("  [t]   - View full readable text")
        print("  [m]   - View metadata again")
        print("  [v]   - Get SEC online viewer URL (for iXBRL filings)")
        print("  [q]   - Quit")
        print()

        choice = input("Your choice: ").strip().lower()

        if choice == 'q':
            break
        elif choice == 'm':
            for key, value in parser.get_metadata().items():
                print(f"  {key.replace('_', ' ').title()}: {value}")
        elif choice == 'v':
            print("\n" + "=" * 80)
            FilingViewer.print_filing_urls(filing_path)
        elif choice == 's':
            print("\nExtracting sections...")
            sections = parser.extract_sections()
            if sections:
                print(f"\nFound {len(sections)} sections:")
                for section_name, content in sections.items():
                    print(f"\n{'=' * 80}")
                    print(f"{section_name.upper()}")
                    print("=" * 80)
                    print(content[:500])  # Show first 500 chars
                    print("...")
                    print(f"[Full section length: {len(content)} characters]")
            else:
                print("No sections found or unable to parse.")
        elif choice == 't':
            print("\nExtracting full readable text...")
            text = parser.extract_main_document_text()
            if text:
                print("\nFirst 1000 characters:")
                print("-" * 80)
                print(text[:1000])
                print("...")
                print(f"\n[Full document length: {len(text)} characters]")
            else:
                print("Could not extract text.")
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(doc_types):
                doc_type = doc_types[idx]
                print(f"\nExtracting: {doc_type}")
                text = parser.extract_html_text(doc_type)
                if text:
                    print("\nFirst 1000 characters:")
                    print("-" * 80)
                    print(text[:1000])
                    print("...")
                    print(f"\n[Full document length: {len(text)} characters]")
                else:
                    print("Could not extract text from this document.")
            else:
                print("Invalid document number.")
        else:
            print("Invalid choice.")


def main():
    """Main interactive interface."""
    print("=" * 80)
    print("SEC FILING EXPLORER")
    print("=" * 80)
    print()

    # List all downloaded filings
    filings = list_downloaded_filings()

    if not filings:
        print("No filings found in download directory.")
        print(f"Download directory: {Config.DOWNLOAD_DIR}")
        print("\nRun download_and_parse.py first to download some filings.")
        return

    print(f"Found {len(filings)} downloaded filings:")
    print()

    # Organize by company
    by_company = {}
    for filing in filings:
        # CIK is typically the second-to-last directory
        parts = filing.parts
        if len(parts) >= 2:
            cik = parts[-2]
            if cik not in by_company:
                by_company[cik] = []
            by_company[cik].append(filing)

    for idx, (cik, cik_filings) in enumerate(sorted(by_company.items()), 1):
        print(f"[{idx}] CIK {cik}: {len(cik_filings)} filings")

    print()
    choice = input("Select a company to explore (number) or 'q' to quit: ").strip()

    if choice.lower() == 'q':
        return

    if not choice.isdigit():
        print("Invalid choice.")
        return

    idx = int(choice) - 1
    companies = sorted(by_company.items())

    if idx < 0 or idx >= len(companies):
        print("Invalid choice.")
        return

    cik, cik_filings = companies[idx]

    print(f"\nFilings for CIK {cik}:")
    print()

    for idx, filing in enumerate(sorted(cik_filings), 1):
        print(f"  [{idx}] {filing.parent.name}/{filing.name}")

    print()
    filing_choice = input("Select a filing to explore (number) or 'q' to quit: ").strip()

    if filing_choice.lower() == 'q':
        return

    if not filing_choice.isdigit():
        print("Invalid choice.")
        return

    filing_idx = int(filing_choice) - 1
    if filing_idx < 0 or filing_idx >= len(cik_filings):
        print("Invalid choice.")
        return

    selected_filing = sorted(cik_filings)[filing_idx]
    explore_filing_interactive(str(selected_filing))


if __name__ == "__main__":
    try:
        Config.validate()
        main()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        print("\nPlease update your .env file with your name and email.")
    except KeyboardInterrupt:
        print("\n\nExiting...")
