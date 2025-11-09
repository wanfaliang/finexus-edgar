"""
Debug script to see what SEC actually returns.
"""
from secedgar.client import NetworkClient
from config import Config

Config.validate()

client = NetworkClient(user_agent=Config.get_user_agent())

# Make a request for Apple 10-K filings
params = {
    "action": "getcompany",
    "CIK": "0000320193",  # Apple
    "type": "10-K",
    "output": "xml",
    "count": "10"
}

print("Fetching SEC data for Apple 10-K filings...")
print(f"URL: {client._prepare_query('cgi-bin/browse-edgar')}")
print(f"Params: {params}\n")

response = client.get_response('cgi-bin/browse-edgar', params)

print("=" * 80)
print("RAW XML RESPONSE (first 2000 chars):")
print("=" * 80)
print(response.text[:2000])
print("...")
print("=" * 80)

# Try parsing it
soup = client.get_soup('cgi-bin/browse-edgar', params)

print("\nParsing results:")
print(f"Parser used: {soup.name if hasattr(soup, 'name') else type(soup)}")

filings = soup.find_all("filing")
print(f"Found {len(filings)} <filing> tags")

if filings:
    print("\nFirst filing details:")
    first = filings[0]
    print(f"  Tags in first filing: {[tag.name for tag in first.find_all()][:10]}")

    type_tag = first.find('type')
    href_tag = first.find('filinghref')

    print(f"  <type> tag: {type_tag}")
    print(f"  <type> text: {type_tag.get_text() if type_tag else 'None'}")
    print(f"  <filinghref> tag: {href_tag}")
    print(f"  <filinghref> text: {href_tag.get_text() if href_tag else 'None'}")
