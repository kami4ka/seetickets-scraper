"""Utility functions for See Tickets scraper."""
import re
from typing import Optional
from urllib.parse import urljoin, urlparse


def clean_text(text: Optional[str]) -> str:
    """
    Clean and normalize text.

    Args:
        text: Input text to clean

    Returns:
        Cleaned text with normalized whitespace
    """
    if not text:
        return ""
    # Remove extra whitespace and normalize
    cleaned = " ".join(text.split())
    return cleaned.strip()


def extract_event_id(url: str) -> str:
    """
    Extract event ID from See Tickets URL.

    Args:
        url: Event URL like /event/event-name/venue/3474111

    Returns:
        Event ID string
    """
    if not url:
        return ""

    # Remove query parameters
    url_path = url.split("?")[0]

    # Extract the last numeric segment from the path
    parts = url_path.rstrip("/").split("/")
    for part in reversed(parts):
        if part.isdigit():
            return part

    return ""


def extract_venue_and_city(venue_text: str) -> tuple:
    """
    Extract venue name and city from combined text.

    Args:
        venue_text: Combined venue text like "53 Degrees, Preston"

    Returns:
        Tuple of (venue_name, city)
    """
    if not venue_text:
        return "", ""

    venue_text = clean_text(venue_text)

    # Split by last comma to separate venue from city
    if ", " in venue_text:
        parts = venue_text.rsplit(", ", 1)
        venue = parts[0].strip()
        city = parts[1].strip() if len(parts) > 1 else ""
        return venue, city

    return venue_text, ""


def make_absolute_url(url: str, base_url: str) -> str:
    """
    Convert relative URL to absolute URL.

    Args:
        url: Relative or absolute URL
        base_url: Base URL for the site

    Returns:
        Absolute URL
    """
    if not url:
        return ""

    if url.startswith(("http://", "https://")):
        return url

    return urljoin(base_url, url)


def extract_status(element_text: str) -> str:
    """
    Extract event status from element text.

    Args:
        element_text: Text containing status information

    Returns:
        Status string
    """
    text_lower = element_text.lower() if element_text else ""

    if "sold out" in text_lower:
        return "Sold Out"
    elif "currently unavailable" in text_lower:
        return "Currently Unavailable"
    elif "contact venue" in text_lower:
        return "Contact Venue"
    elif "join waiting list" in text_lower:
        return "Waiting List"

    return "Available"


def parse_pagination_info(text: str) -> tuple:
    """
    Parse pagination info like "1 of 16".

    Args:
        text: Pagination text

    Returns:
        Tuple of (current_page, total_pages)
    """
    if not text:
        return 1, 1

    match = re.search(r"(\d+)\s+of\s+(\d+)", text)
    if match:
        return int(match.group(1)), int(match.group(2))

    return 1, 1


def build_search_url(base_url: str, query: str, category: str, page: int = 1) -> str:
    """
    Build search URL with parameters.

    Args:
        base_url: Base URL for the site
        query: Search query
        category: Category ID
        page: Page number (1-indexed)

    Returns:
        Complete search URL
    """
    if page == 1:
        return f"{base_url}/search?q={query}&c={category}"
    else:
        return f"{base_url}/search/{page}?q={query}&c={category}"
