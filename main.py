#!/usr/bin/env python3
"""
See Tickets Event Scraper - CLI Entry Point

Scrape event listings from See Tickets using the ScrapingAnt API.
"""
import argparse
import os
import sys

from config import Config
from scraper import SeeTicketsScraper


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Scrape event listings from See Tickets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scrape default search (london, pop category)
  python main.py

  # Scrape with custom search query
  python main.py --query "manchester" --category "5"

  # Scrape multiple pages
  python main.py --query "london" --pages 3

  # Scrape a specific tour page
  python main.py --tour "/tour/lily-allen"

  # Custom output file
  python main.py --output "my_events.csv"
        """,
    )

    parser.add_argument(
        "--query", "-q",
        default=Config.DEFAULT_SEARCH_QUERY,
        help=f"Search query (default: {Config.DEFAULT_SEARCH_QUERY})",
    )
    parser.add_argument(
        "--category", "-c",
        default=Config.DEFAULT_CATEGORY,
        help=f"Category ID (default: {Config.DEFAULT_CATEGORY} for Pop/Music)",
    )
    parser.add_argument(
        "--pages", "-p",
        type=int,
        default=None,
        help="Maximum number of pages to scrape (default: all)",
    )
    parser.add_argument(
        "--tour", "-t",
        default=None,
        help="Tour/artist page URL or path to scrape instead of search",
    )
    parser.add_argument(
        "--output", "-o",
        default=Config.DEFAULT_OUTPUT_FILE,
        help=f"Output CSV filename (default: {Config.DEFAULT_OUTPUT_FILE})",
    )
    parser.add_argument(
        "--output-dir",
        default=Config.OUTPUT_DIR,
        help=f"Output directory (default: {Config.OUTPUT_DIR})",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output",
    )

    args = parser.parse_args()

    # Check for API key
    api_key = os.getenv("SCRAPINGANT_API_KEY")
    if not api_key:
        print("Error: SCRAPINGANT_API_KEY environment variable is required.")
        print("Get your free API key at: https://scrapingant.com/")
        sys.exit(1)

    try:
        scraper = SeeTicketsScraper(api_key=api_key, verbose=args.verbose)

        if args.tour:
            # Scrape a specific tour page
            print(f"Scraping tour page: {args.tour}")
            collection = scraper.scrape_tour_page(args.tour)
        else:
            # Scrape search results
            print(f"Scraping search results for: '{args.query}' (category: {args.category})")
            if args.pages:
                print(f"Maximum pages: {args.pages}")
            collection = scraper.scrape_multiple_pages(
                query=args.query,
                category=args.category,
                max_pages=args.pages,
            )

        if len(collection) == 0:
            print("No events found.")
            sys.exit(0)

        # Export to CSV
        output_path = os.path.join(args.output_dir, args.output)
        collection.to_csv(output_path)

        print(f"\nSuccessfully scraped {len(collection)} events")
        print(f"Results saved to: {output_path}")

        # Print summary
        venues = collection.get_unique_venues()
        cities = collection.get_unique_cities()
        print(f"Unique venues: {len(venues)}")
        print(f"Unique cities: {len(cities)}")

    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
