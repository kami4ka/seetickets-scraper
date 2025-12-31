"""Configuration settings for See Tickets scraper."""
import os


class Config:
    """Scraper configuration."""

    # ScrapingAnt API settings
    SCRAPINGANT_API_KEY = os.getenv("SCRAPINGANT_API_KEY", "")
    SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"

    # See Tickets base URL
    BASE_URL = "https://www.seetickets.com"

    # Default search parameters
    DEFAULT_SEARCH_QUERY = "london"
    DEFAULT_CATEGORY = "5"  # Pop/Music category

    # CSS Selectors for event extraction
    SELECTORS = {
        "event_list": "main ul li article",
        "event_link": "a[href*='/event/']",
        "event_image": "img",
        "event_title": "a[href*='/event/'] > div:last-of-type",
        "time_elements": "time",
        "status_sold_out": ".sold-out, [class*='sold']",
        "artist_link": "aside a[href*='/artist/']",
        "pagination_info": "nav p",
        "next_page_link": "nav a[href*='/search/']",
    }

    # Request settings
    REQUEST_DELAY = 2  # Delay between requests in seconds
    BROWSER_RENDERING = True  # Enable JavaScript rendering

    # Output settings
    OUTPUT_DIR = "output"
    DEFAULT_OUTPUT_FILE = "seetickets_events.csv"
