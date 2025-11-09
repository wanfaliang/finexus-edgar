"""
Simple test to verify downloads work.
"""
from datetime import date
from secedgar import filings, FilingType
from config import Config

# Validate config
Config.validate()

print("Testing download functionality...\n")

# Test 1: Simple download without date filter
print("Test 1: Download Apple's most recent 10-K (no date filter)")
try:
    test1 = filings(
        cik_lookup="aapl",
        filing_type=FilingType.FILING_10K,
        count=1,  # Just 1 filing
        **Config.get_network_client_kwargs()
    )
    urls = test1.get_urls()
    print(f"[OK] Found {len(urls.get('aapl', []))} filing(s)")
    if urls.get('aapl', []):
        print(f"  URL: {urls.get('aapl', ['None'])[0][:80]}...")
except Exception as e:
    print(f"[ERROR] {e}")

print()

# Test 2: Download with date range
print("Test 2: Download Apple 10-Q from 2023")
try:
    test2 = filings(
        cik_lookup="aapl",
        filing_type=FilingType.FILING_10Q,
        start_date=date(2023, 1, 1),
        end_date=date(2023, 12, 31),
        count=2,
        **Config.get_network_client_kwargs()
    )
    urls = test2.get_urls()
    print(f"[OK] Found {len(urls.get('aapl', []))} filing(s)")
    for i, url in enumerate(urls.get('aapl', [])[:2], 1):
        print(f"  [{i}] {url[:80]}...")
except Exception as e:
    print(f"[ERROR] {e}")

print()

# Test 3: Download different company
print("Test 3: Download Microsoft 10-K")
try:
    test3 = filings(
        cik_lookup="msft",
        filing_type=FilingType.FILING_10K,
        count=1,
        **Config.get_network_client_kwargs()
    )
    urls = test3.get_urls()
    print(f"[OK] Found {len(urls.get('msft', []))} filing(s)")
except Exception as e:
    print(f"[ERROR] {e}")

print("\n" + "=" * 80)
print("Testing complete!")
print("\nIf all tests passed, run: python download_and_parse.py")
