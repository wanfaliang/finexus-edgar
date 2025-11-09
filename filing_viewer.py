"""
SEC Filing Viewer - Get human-readable versions of filings.

Modern SEC filings use iXBRL which can be hard to parse. This module helps you:
1. Get the SEC's rendered HTML version (most readable)
2. Extract specific financial data from iXBRL
3. Access the filing through SEC's online viewer
"""
import re
from pathlib import Path
from typing import Optional


class FilingViewer:
    """Helper to access readable versions of SEC filings."""

    @staticmethod
    def get_accession_number_from_file(file_path: str) -> Optional[str]:
        """
        Extract accession number from filing file name.

        Args:
            file_path: Path to SEC filing file

        Returns:
            Accession number (e.g., '0000320193-23-000077')
        """
        # Accession numbers are usually the filename
        filename = Path(file_path).name

        # Pattern: 10 digits - 2 digits - 6 digits
        pattern = r'\d{10}-\d{2}-\d{6}'
        match = re.search(pattern, filename)

        if match:
            return match.group(0)

        # Sometimes it's the filename itself
        if re.match(pattern, filename):
            return filename

        return None

    @staticmethod
    def get_cik_from_accession(accession_number: str) -> str:
        """
        Extract CIK from accession number.

        Args:
            accession_number: e.g., '0000320193-23-000077'

        Returns:
            CIK number (e.g., '0000320193')
        """
        return accession_number.split('-')[0]

    @staticmethod
    def get_sec_viewer_url(accession_number: str) -> str:
        """
        Get URL to SEC's online document viewer.

        This shows the filing in SEC's rendered format, which is much more readable
        than the raw text file.

        Args:
            accession_number: e.g., '0000320193-23-000077'

        Returns:
            URL to SEC viewer
        """
        cik = FilingViewer.get_cik_from_accession(accession_number)
        # Remove dashes from accession number for the path
        accession_no_dashes = accession_number.replace('-', '')

        return (f"https://www.sec.gov/cgi-bin/viewer?"
                f"action=view&cik={cik}&accession_number={accession_number}&"
                f"xbrl_type=v")

    @staticmethod
    def get_sec_filing_url(accession_number: str, filename: str = None) -> str:
        """
        Get direct URL to a specific document in the filing.

        Args:
            accession_number: e.g., '0000320193-23-000077'
            filename: Specific document filename (optional)
                     e.g., 'aapl-20230930.htm'

        Returns:
            URL to the document
        """
        cik = FilingViewer.get_cik_from_accession(accession_number)
        cik_no_leading_zeros = str(int(cik))  # Remove leading zeros
        accession_no_dashes = accession_number.replace('-', '')

        if filename:
            return (f"https://www.sec.gov/Archives/edgar/data/{cik_no_leading_zeros}/"
                   f"{accession_no_dashes}/{filename}")
        else:
            # Return the index page
            return (f"https://www.sec.gov/cgi-bin/browse-edgar?"
                   f"action=getcompany&CIK={cik}&type=&dateb=&owner=exclude&"
                   f"count=40&search_text=")

    @staticmethod
    def get_filing_info(file_path: str):
        """
        Get useful URLs for accessing a filing online.

        Args:
            file_path: Path to local filing file

        Returns:
            Dictionary with URLs
        """
        accession = FilingViewer.get_accession_number_from_file(file_path)

        if not accession:
            return {"error": "Could not extract accession number from filename"}

        return {
            "accession_number": accession,
            "cik": FilingViewer.get_cik_from_accession(accession),
            "viewer_url": FilingViewer.get_sec_viewer_url(accession),
            "filing_page": FilingViewer.get_sec_filing_url(accession),
            "message": "Open viewer_url in browser for readable version"
        }

    @staticmethod
    def print_filing_urls(file_path: str):
        """Print useful URLs for a filing."""
        info = FilingViewer.get_filing_info(file_path)

        if "error" in info:
            print(f"Error: {info['error']}")
            return

        print("=" * 80)
        print("SEC FILING ONLINE VIEWER")
        print("=" * 80)
        print()
        print(f"Accession Number: {info['accession_number']}")
        print(f"CIK: {info['cik']}")
        print()
        print("📄 View Rendered Filing (Most Readable):")
        print(f"   {info['viewer_url']}")
        print()
        print("📋 View Filing Page:")
        print(f"   {info['filing_page']}")
        print()
        print("💡 TIP: The 'Rendered Filing' shows the document as intended,")
        print("        with proper formatting and without XBRL tags.")
        print("=" * 80)


def view_filing(file_path: str):
    """
    Display URLs to view a filing online.

    This is useful for modern iXBRL filings which are hard to parse.

    Args:
        file_path: Path to downloaded SEC filing
    """
    FilingViewer.print_filing_urls(file_path)


# Example usage
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python filing_viewer.py <path_to_filing>")
        print("\nExample:")
        print("  python filing_viewer.py ./sec_filings/0000320193/10-K/0000320193-23-000077")
        print("\nThis will show you URLs to view the filing in SEC's online viewer,")
        print("which renders iXBRL filings in a readable format.")
        sys.exit(1)

    file_path = sys.argv[1]
    view_filing(file_path)
