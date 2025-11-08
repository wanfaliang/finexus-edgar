"""
Example script demonstrating how to download SEC filings using the config module.
"""
from datetime import date
from secedgar import filings, FilingType
from config import Config, get_user_agent, get_download_dir


def main():
    """Main function to demonstrate downloading SEC filings."""

    # Validate configuration
    try:
        Config.validate()
        Config.print_config()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        print("\nPlease update your .env file with your name and email.")
        return

    # Example 1: Download 10-K filings for Apple
    print("\nExample 1: Downloading Apple 10-K filings...")
    apple_filings = filings(
        cik_lookup="aapl",
        filing_type=FilingType.FILING_10K,
        start_date=date(2020, 1, 1),
        user_agent=get_user_agent(),
        count=5
    )

    # Get URLs without downloading
    urls = apple_filings.get_urls()
    print(f"Found {len(urls.get('aapl', []))} filings for Apple")

    # Uncomment to actually download:
    # apple_filings.save(str(get_download_dir()))
    # print(f"Files saved to: {get_download_dir()}")

    # Example 2: Download multiple companies
    print("\nExample 2: Downloading 10-Q filings for multiple companies...")
    multi_filings = filings(
        cik_lookup=["aapl", "msft", "googl"],
        filing_type=FilingType.FILING_10Q,
        start_date=date(2023, 1, 1),
        user_agent=get_user_agent(),
        count=3
    )

    urls = multi_filings.get_urls()
    for company, company_urls in urls.items():
        print(f"  {company}: {len(company_urls)} filings found")

    # Uncomment to actually download:
    # multi_filings.save(str(get_download_dir()))

    # Example 3: Download daily filings
    print("\nExample 3: Getting all filings from a specific date...")
    daily_filings = filings(
        start_date=date(2024, 1, 15),
        end_date=date(2024, 1, 15),
        user_agent=get_user_agent()
    )

    # Uncomment to get URLs and download:
    # daily_urls = daily_filings.get_urls()
    # print(f"Found {len(daily_urls)} filings on that date")
    # daily_filings.save(str(get_download_dir()))

    # Example 4: Download with custom network settings
    print("\nExample 4: Download with custom NetworkClient settings...")
    custom_filings = filings(
        cik_lookup="tsla",
        filing_type=FilingType.FILING_8K,
        start_date=date(2023, 1, 1),
        **Config.get_network_client_kwargs()  # Use all settings from config
    )

    urls = custom_filings.get_urls()
    print(f"Found {len(urls.get('tsla', []))} 8-K filings for Tesla")

    # Uncomment to download:
    # custom_filings.save(str(get_download_dir()))

    print("\n" + "=" * 60)
    print("Examples completed!")
    print("Uncomment the .save() lines to actually download files.")
    print("=" * 60)


if __name__ == "__main__":
    main()
