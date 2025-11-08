"""
Configuration module for SEC-EDGAR filing downloader.
Loads settings from .env file.
"""
import os
from pathlib import Path
from typing import Optional

# Try to load python-dotenv if available
try:
    from dotenv import load_dotenv
    # Load environment variables from .env file
    env_path = Path(__file__).parent / '.env'
    load_dotenv(dotenv_path=env_path)
except ImportError:
    print("Warning: python-dotenv not installed. Using system environment variables only.")
    print("Install with: pip install python-dotenv")


class Config:
    """Configuration class for SEC-EDGAR settings."""

    # Required settings
    USER_NAME: str = os.getenv('USER_NAME', 'Your Name')
    USER_EMAIL: str = os.getenv('USER_EMAIL', 'your.email@example.com')

    # Optional settings
    DOWNLOAD_DIR: str = os.getenv('DOWNLOAD_DIR', './sec_filings')
    RETRY_COUNT: int = int(os.getenv('RETRY_COUNT', '3'))
    BATCH_SIZE: int = int(os.getenv('BATCH_SIZE', '10'))
    BACKOFF_FACTOR: float = float(os.getenv('BACKOFF_FACTOR', '0'))
    RATE_LIMIT: int = int(os.getenv('RATE_LIMIT', '10'))

    @classmethod
    def get_user_agent(cls) -> str:
        """
        Get formatted user agent string for SEC EDGAR API.

        Returns:
            str: Formatted user agent string "Name (email)"
        """
        return f"{cls.USER_NAME} ({cls.USER_EMAIL})"

    @classmethod
    def validate(cls) -> bool:
        """
        Validate that required configuration is set.

        Returns:
            bool: True if configuration is valid

        Raises:
            ValueError: If required configuration is missing
        """
        if cls.USER_NAME == 'Your Name' or cls.USER_EMAIL == 'your.email@example.com':
            raise ValueError(
                "Please configure USER_NAME and USER_EMAIL in .env file.\n"
                "See .env.example for template."
            )

        if cls.RATE_LIMIT > 10:
            raise ValueError(
                "RATE_LIMIT must be <= 10 to comply with SEC fair access policy.\n"
                "Higher rates may result in temporary IP ban."
            )

        return True

    @classmethod
    def get_network_client_kwargs(cls) -> dict:
        """
        Get keyword arguments for NetworkClient initialization.

        Returns:
            dict: Keyword arguments for NetworkClient
        """
        return {
            'user_agent': cls.get_user_agent(),
            'retry_count': cls.RETRY_COUNT,
            'batch_size': cls.BATCH_SIZE,
            'backoff_factor': cls.BACKOFF_FACTOR,
            'rate_limit': cls.RATE_LIMIT
        }

    @classmethod
    def ensure_download_dir(cls) -> Path:
        """
        Ensure download directory exists.

        Returns:
            Path: Path object for download directory
        """
        download_path = Path(cls.DOWNLOAD_DIR)
        download_path.mkdir(parents=True, exist_ok=True)
        return download_path

    @classmethod
    def print_config(cls) -> None:
        """Print current configuration."""
        print("=" * 60)
        print("SEC-EDGAR Configuration")
        print("=" * 60)
        print(f"User Agent: {cls.get_user_agent()}")
        print(f"Download Directory: {cls.DOWNLOAD_DIR}")
        print(f"Retry Count: {cls.RETRY_COUNT}")
        print(f"Batch Size: {cls.BATCH_SIZE}")
        print(f"Backoff Factor: {cls.BACKOFF_FACTOR}")
        print(f"Rate Limit: {cls.RATE_LIMIT} requests/second")
        print("=" * 60)


# Convenience functions
def get_user_agent() -> str:
    """Get the configured user agent string."""
    return Config.get_user_agent()


def get_download_dir() -> Path:
    """Get the download directory path."""
    return Config.ensure_download_dir()


def get_client_kwargs() -> dict:
    """Get NetworkClient keyword arguments."""
    return Config.get_network_client_kwargs()


# Validate configuration on import (optional - comment out if you want manual validation)
# Config.validate()
