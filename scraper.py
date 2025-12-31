"""See Tickets event scraper using ScrapingAnt API."""
import time
from typing import List, Optional

import requests
from bs4 import BeautifulSoup

from config import Config
from models import Event, EventCollection
from utils import (
    clean_text,
    extract_event_id,
    extract_venue_and_city,
    make_absolute_url,
    extract_status,
    parse_pagination_info,
    build_search_url,
)


class SeeTicketsScraper:
    """Scraper for See Tickets event listings."""

    def __init__(self, api_key: Optional[str] = None, verbose: bool = False):
        """
        Initialize the scraper.

        Args:
            api_key: ScrapingAnt API key (uses env var if not provided)
            verbose: Enable verbose output
        """
        self.api_key = api_key or Config.SCRAPINGANT_API_KEY
        self.verbose = verbose
        self.base_url = Config.BASE_URL

        if not self.api_key:
            raise ValueError(
                "ScrapingAnt API key is required. "
                "Set SCRAPINGANT_API_KEY environment variable or pass api_key parameter."
            )

    def _log(self, message: str) -> None:
        """Print message if verbose mode is enabled."""
        if self.verbose:
            print(message)

    def _fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch page content using ScrapingAnt API.

        Args:
            url: URL to fetch

        Returns:
            HTML content or None if failed
        """
        params = {
            "url": url,
            "x-api-key": self.api_key,
            "browser": str(Config.BROWSER_RENDERING).lower(),
        }

        self._log(f"Fetching: {url}")

        try:
            response = requests.get(
                Config.SCRAPINGANT_API_URL,
                params=params,
                timeout=60,
            )
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            self._log(f"Error fetching {url}: {e}")
            return None

    def _parse_event(self, article: BeautifulSoup) -> Optional[Event]:
        """
        Parse a single event from an article element.

        Args:
            article: BeautifulSoup article element

        Returns:
            Event object or None if parsing failed
        """
        try:
            # Find the main event link
            link = article.find("a", href=lambda x: x and "/event/" in x)
            if not link:
                return None

            href = link.get("href", "")
            event_url = make_absolute_url(href, self.base_url)
            event_id = extract_event_id(href)

            # Get all text content from the link
            link_text = link.get_text(separator="\n", strip=True)
            lines = [line.strip() for line in link_text.split("\n") if line.strip()]

            # Extract title (usually first meaningful text after image)
            title = ""
            venue_city = ""
            date = ""
            event_time = ""
            status = "Available"

            # Find time elements
            time_elements = link.find_all("time")
            if time_elements:
                date = clean_text(time_elements[0].get_text())
                if len(time_elements) > 1:
                    event_time = clean_text(time_elements[1].get_text())

            # Parse text lines to extract title and venue
            # Skip duplicates and time-related text
            seen_texts = set()
            meaningful_lines = []
            for line in lines:
                line_clean = clean_text(line)
                if line_clean and line_clean not in seen_texts:
                    # Skip if it's a date or time we already captured
                    if line_clean == date or line_clean == event_time:
                        continue
                    # Skip status indicators
                    if any(
                        s in line_clean.lower()
                        for s in [
                            "sold out",
                            "currently unavailable",
                            "contact venue",
                            "join waiting list",
                            "partner site",
                        ]
                    ):
                        status = extract_status(line_clean)
                        continue
                    seen_texts.add(line_clean)
                    meaningful_lines.append(line_clean)

            # First unique line is usually the title, second is venue
            if meaningful_lines:
                title = meaningful_lines[0]
            if len(meaningful_lines) > 1:
                venue_city = meaningful_lines[1]

            # Extract venue and city
            venue, city = extract_venue_and_city(venue_city)

            # Try to get artist from complementary section
            artist = ""
            aside = article.find("aside") or article.find("complementary")
            if aside:
                artist_link = aside.find("a", href=lambda x: x and "/artist/" in x)
                if artist_link:
                    artist = clean_text(artist_link.get_text())

            if not title or not event_id:
                return None

            return Event(
                event_id=event_id,
                title=title,
                venue=venue,
                city=city,
                date=date,
                time=event_time,
                status=status,
                artist=artist,
                url=event_url,
            )

        except Exception as e:
            self._log(f"Error parsing event: {e}")
            return None

    def _get_pagination_info(self, soup: BeautifulSoup) -> tuple:
        """
        Extract pagination information from the page.

        Args:
            soup: BeautifulSoup object of the page

        Returns:
            Tuple of (current_page, total_pages)
        """
        # Look for pagination info like "1 of 16" in any nav element
        navs = soup.find_all("nav")
        for nav in navs:
            nav_text = nav.get_text()
            if " of " in nav_text:
                return parse_pagination_info(nav_text)

        return 1, 1

    def scrape_search_page(
        self, query: str, category: str = "5", page: int = 1
    ) -> tuple:
        """
        Scrape a single search results page.

        Args:
            query: Search query
            category: Category ID
            page: Page number

        Returns:
            Tuple of (list of Events, total_pages)
        """
        url = build_search_url(self.base_url, query, category, page)
        html = self._fetch_page(url)

        if not html:
            return [], 1

        soup = BeautifulSoup(html, "lxml")
        events = []

        # Find all article elements in the main content
        main = soup.find("main")
        if main:
            articles = main.find_all("article")
            self._log(f"Found {len(articles)} article elements")

            for article in articles:
                event = self._parse_event(article)
                if event:
                    events.append(event)

        current_page, total_pages = self._get_pagination_info(soup)
        self._log(f"Page {current_page} of {total_pages}, extracted {len(events)} events")

        return events, total_pages

    def scrape_multiple_pages(
        self,
        query: str,
        category: str = "5",
        max_pages: Optional[int] = None,
    ) -> EventCollection:
        """
        Scrape multiple pages of search results.

        Args:
            query: Search query
            category: Category ID
            max_pages: Maximum number of pages to scrape (None for all)

        Returns:
            EventCollection with all scraped events
        """
        collection = EventCollection()
        current_page = 1

        while True:
            events, total_pages = self.scrape_search_page(query, category, current_page)
            collection.add_events(events)

            self._log(
                f"Scraped page {current_page}/{total_pages}, "
                f"total events: {len(collection)}"
            )

            # Check if we should continue
            if current_page >= total_pages:
                break
            if max_pages and current_page >= max_pages:
                break

            current_page += 1
            time.sleep(Config.REQUEST_DELAY)

        return collection

    def scrape_tour_page(self, tour_url: str) -> EventCollection:
        """
        Scrape events from a tour/artist page.

        Args:
            tour_url: URL or path to the tour page

        Returns:
            EventCollection with all events from the tour
        """
        url = make_absolute_url(tour_url, self.base_url)
        html = self._fetch_page(url)

        if not html:
            return EventCollection()

        soup = BeautifulSoup(html, "lxml")
        collection = EventCollection()

        # Find all article elements
        main = soup.find("main")
        if main:
            articles = main.find_all("article")
            self._log(f"Found {len(articles)} events on tour page")

            for article in articles:
                event = self._parse_event(article)
                if event:
                    collection.add_event(event)

        self._log(f"Extracted {len(collection)} events from tour page")
        return collection
