"""
SEC EDGAR Filing Parser
Extracts readable sections from complex SEC filing text files.
"""
import re
import os
from pathlib import Path
from typing import Dict, List, Optional
from bs4 import BeautifulSoup


class FilingParser:
    """Parse SEC EDGAR filing text files into readable components."""

    def __init__(self, filing_path: str):
        """
        Initialize parser with a filing file.

        Args:
            filing_path: Path to the SEC filing text file
        """
        self.filing_path = Path(filing_path)
        with open(self.filing_path, 'r', encoding='utf-8', errors='ignore') as f:
            self.raw_text = f.read()

        self.documents = {}
        self.metadata = {}
        self._parse_filing()

    def _parse_filing(self):
        """Parse the filing into components."""
        # Extract metadata from header
        self._extract_metadata()
        # Split into documents
        self._split_documents()

    def _extract_metadata(self):
        """Extract metadata from SEC-HEADER section."""
        header_match = re.search(r'<SEC-HEADER>(.*?)</SEC-HEADER>',
                                 self.raw_text, re.DOTALL)
        if header_match:
            header_text = header_match.group(1)

            # Extract key metadata fields
            patterns = {
                'accession_number': r'ACCESSION NUMBER:\s+(\S+)',
                'filing_type': r'CONFORMED SUBMISSION TYPE:\s+(\S+)',
                'filing_date': r'FILED AS OF DATE:\s+(\S+)',
                'company_name': r'COMPANY CONFORMED NAME:\s+(.+)',
                'cik': r'CENTRAL INDEX KEY:\s+(\S+)',
                'fiscal_year_end': r'FISCAL YEAR END:\s+(\S+)',
            }

            for key, pattern in patterns.items():
                match = re.search(pattern, header_text)
                if match:
                    self.metadata[key] = match.group(1).strip()

    def _split_documents(self):
        """Split filing into individual documents."""
        # Find all <DOCUMENT> sections
        doc_pattern = re.compile(
            r'<DOCUMENT>(.*?)</DOCUMENT>',
            re.DOTALL
        )

        for idx, doc_match in enumerate(doc_pattern.finditer(self.raw_text)):
            doc_text = doc_match.group(1)

            # Extract document type and sequence
            doc_type_match = re.search(r'<TYPE>(.+)', doc_text)
            doc_type = doc_type_match.group(1).strip() if doc_type_match else f'UNKNOWN_{idx}'

            # Extract text content
            text_match = re.search(r'<TEXT>(.*?)</TEXT>', doc_text, re.DOTALL)
            if text_match:
                content = text_match.group(1)
                self.documents[doc_type] = content

    def get_metadata(self) -> Dict[str, str]:
        """
        Get filing metadata.

        Returns:
            Dictionary of metadata fields
        """
        return self.metadata

    def get_document_types(self) -> List[str]:
        """
        Get list of document types in this filing.

        Returns:
            List of document type names
        """
        return list(self.documents.keys())

    def get_document(self, doc_type: str) -> Optional[str]:
        """
        Get a specific document by type.

        Args:
            doc_type: Document type (e.g., '10-K', 'EX-31.1')

        Returns:
            Document content as string, or None if not found
        """
        return self.documents.get(doc_type)

    def extract_html_text(self, doc_type: str) -> Optional[str]:
        """
        Extract clean text from HTML document.

        Args:
            doc_type: Document type to extract

        Returns:
            Clean text without HTML tags
        """
        content = self.get_document(doc_type)
        if not content:
            return None

        # Check if this is an iXBRL document
        if self._is_ixbrl_document(content):
            return self._extract_ixbrl_text(content)

        # Parse HTML and extract text
        soup = BeautifulSoup(content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Get text
        text = soup.get_text()

        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)

        return text

    def _is_ixbrl_document(self, content: str) -> bool:
        """Check if document is inline XBRL format."""
        # Look for iXBRL namespaces and tags
        ixbrl_indicators = [
            'xmlns:ix=',
            'xmlns:xbrli=',
            'http://www.xbrl.org',
            '<ix:',
            'inline xbrl'
        ]
        content_lower = content.lower()
        return any(indicator.lower() in content_lower for indicator in ixbrl_indicators)

    def _extract_ixbrl_text(self, content: str) -> str:
        """
        Extract readable text from inline XBRL document.

        iXBRL embeds financial data in HTML with special tags.
        We need to extract the visible text while filtering XBRL metadata.
        """
        soup = BeautifulSoup(content, 'html.parser')

        # Remove elements that contain only XBRL metadata
        for tag in soup.find_all(['script', 'style']):
            tag.decompose()

        # Remove hidden XBRL context and schema references
        for tag in soup.find_all(['ix:hidden', 'xbrli:context', 'xbrli:unit']):
            tag.decompose()

        # Remove elements with display:none
        for tag in soup.find_all(style=re.compile(r'display:\s*none', re.I)):
            tag.decompose()

        # Get text from body if available
        body = soup.find('body')
        if body:
            text = body.get_text(separator='\n', strip=True)
        else:
            text = soup.get_text(separator='\n', strip=True)

        # Clean up XBRL namespace declarations that leaked through
        # These are long strings of URLs that aren't readable
        lines = []
        for line in text.split('\n'):
            line = line.strip()
            # Skip lines that are pure XBRL namespace URLs
            if line and not self._is_xbrl_namespace_line(line):
                lines.append(line)

        # Remove excessive blank lines
        cleaned_lines = []
        prev_blank = False
        for line in lines:
            is_blank = len(line.strip()) == 0
            if not (is_blank and prev_blank):
                cleaned_lines.append(line)
            prev_blank = is_blank

        return '\n'.join(cleaned_lines)

    def _is_xbrl_namespace_line(self, line: str) -> bool:
        """Check if a line is pure XBRL namespace/metadata."""
        # Characteristics of XBRL metadata lines:
        # - Very long URLs
        # - Multiple http:// in one line
        # - XBRL-specific patterns
        xbrl_patterns = [
            r'http://fasb\.org/us-gaap/',
            r'http://xbrl\.org/',
            r'xmlns:',
            r'^iso4217:',
            r'^xbrli:',
            r'^us-gaap:',
            r'^dei:',
        ]

        # If line has multiple URLs, it's likely metadata
        url_count = line.count('http://')
        if url_count > 3:
            return True

        # Check for XBRL-specific patterns
        for pattern in xbrl_patterns:
            if re.search(pattern, line):
                # But if it also has readable text, keep it
                # Check if line has substantial non-URL content
                non_url_content = re.sub(r'https?://[^\s]+', '', line).strip()
                if len(non_url_content) < 20:
                    return True

        return False

    def extract_main_document_text(self) -> Optional[str]:
        """
        Extract text from the main filing document (usually first document).

        Returns:
            Clean text of main document
        """
        if not self.documents:
            return None

        # Try common main document types
        main_types = [
            self.metadata.get('filing_type', ''),
            '10-K',
            '10-Q',
            '8-K',
            '10-K/A',
            '10-Q/A'
        ]

        for doc_type in main_types:
            if doc_type in self.documents:
                return self.extract_html_text(doc_type)

        # Fall back to first document
        first_doc_type = list(self.documents.keys())[0]
        return self.extract_html_text(first_doc_type)

    def extract_sections(self, doc_type: str = None) -> Dict[str, str]:
        """
        Extract specific sections from a 10-K or 10-Q filing.

        Args:
            doc_type: Document type to parse (auto-detect if None)

        Returns:
            Dictionary mapping section names to content
        """
        if doc_type is None:
            doc_type = self.metadata.get('filing_type', '')

        content = self.get_document(doc_type)
        if not content:
            return {}

        sections = {}

        # Common section patterns for 10-K
        section_patterns = {
            'Item 1': r'(?:>|\n)\s*item\s+1[\s\.]+(?:business|description)',
            'Item 1A': r'(?:>|\n)\s*item\s+1a[\s\.]+risk\s+factors',
            'Item 7': r'(?:>|\n)\s*item\s+7[\s\.]+management.*?discussion',
            'Item 8': r'(?:>|\n)\s*item\s+8[\s\.]+financial\s+statements',
            'Item 9A': r'(?:>|\n)\s*item\s+9a[\s\.]+controls',
        }

        soup = BeautifulSoup(content, 'html.parser')
        full_text = soup.get_text()

        for section_name, pattern in section_patterns.items():
            match = re.search(pattern, full_text, re.IGNORECASE | re.MULTILINE)
            if match:
                start_pos = match.start()
                # Find next section or end
                next_match = None
                for next_pattern in section_patterns.values():
                    next_search = re.search(next_pattern, full_text[start_pos + 100:],
                                          re.IGNORECASE | re.MULTILINE)
                    if next_search:
                        if next_match is None or next_search.start() < next_match.start():
                            next_match = next_search

                if next_match:
                    end_pos = start_pos + 100 + next_match.start()
                    sections[section_name] = full_text[start_pos:end_pos].strip()
                else:
                    sections[section_name] = full_text[start_pos:start_pos + 5000].strip()

        return sections

    def save_readable_text(self, output_path: str):
        """
        Save a readable version of the filing to a text file.

        Args:
            output_path: Where to save the readable version
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            # Write metadata
            f.write("=" * 80 + "\n")
            f.write("SEC FILING SUMMARY\n")
            f.write("=" * 80 + "\n\n")

            for key, value in self.metadata.items():
                f.write(f"{key.upper().replace('_', ' ')}: {value}\n")

            f.write("\n" + "=" * 80 + "\n")
            f.write("DOCUMENT TYPES IN THIS FILING\n")
            f.write("=" * 80 + "\n\n")

            for doc_type in self.get_document_types():
                f.write(f"  - {doc_type}\n")

            f.write("\n" + "=" * 80 + "\n")
            f.write("MAIN DOCUMENT TEXT\n")
            f.write("=" * 80 + "\n\n")

            main_text = self.extract_main_document_text()
            if main_text:
                f.write(main_text)
            else:
                f.write("Could not extract main document text.\n")

        print(f"Readable version saved to: {output_path}")

    def print_summary(self):
        """Print a summary of the filing to console."""
        print("=" * 80)
        print("SEC FILING SUMMARY")
        print("=" * 80)
        print()

        for key, value in self.metadata.items():
            print(f"{key.upper().replace('_', ' ')}: {value}")

        print()
        print("=" * 80)
        print("DOCUMENTS IN THIS FILING:")
        print("=" * 80)

        for doc_type in self.get_document_types():
            print(f"  - {doc_type}")

        print()


def parse_filing(filing_path: str) -> FilingParser:
    """
    Convenience function to parse a filing.

    Args:
        filing_path: Path to SEC filing text file

    Returns:
        FilingParser instance
    """
    return FilingParser(filing_path)


# Example usage
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python filing_parser.py <path_to_filing.txt>")
        print("\nExample:")
        print("  python filing_parser.py ./sec_filings/0000320193/10-K/0000320193-23-000077")
        sys.exit(1)

    filing_path = sys.argv[1]

    if not os.path.exists(filing_path):
        print(f"Error: File not found: {filing_path}")
        sys.exit(1)

    print(f"Parsing filing: {filing_path}\n")

    parser = FilingParser(filing_path)
    parser.print_summary()

    # Save readable version
    output_path = filing_path + "_readable.txt"
    parser.save_readable_text(output_path)

    print(f"\nTo extract specific sections, use:")
    print(f"  sections = parser.extract_sections()")
