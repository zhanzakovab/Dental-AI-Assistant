import os
from typing import Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def get_openai_api_key() -> Optional[str]:
    """Get OpenAI API key from environment variable."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")
    return api_key

def get_google_calendar_credentials_path() -> Optional[str]:
    """Get path to Google Calendar credentials JSON file."""
    return os.getenv("GOOGLE_CALENDAR_CREDENTIALS_PATH")

def get_google_calendar_token_path() -> Optional[str]:
    """Get path to store Google Calendar OAuth token."""
    return os.getenv("GOOGLE_CALENDAR_TOKEN_PATH", "token.json")

