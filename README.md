# See Tickets Event Scraper

A Python web scraper for extracting event listings from [See Tickets](https://www.seetickets.com/) using the [ScrapingAnt](https://scrapingant.com/) API.

## Features

- Scrape event listings from See Tickets search results
- Support for tour/artist page scraping
- Extract event details: title, venue, city, date, time, status, artist, and URL
- Export results to CSV format
- Multi-page scraping with pagination support
- JavaScript rendering support via ScrapingAnt

## Prerequisites

- Python 3.8+
- ScrapingAnt API key ([Get your free API key](https://scrapingant.com/))

## Installation

1. Clone this repository:
```bash
git clone https://github.com/kami4ka/seetickets-scraper.git
cd seetickets-scraper
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set your ScrapingAnt API key:
```bash
export SCRAPINGANT_API_KEY="your-api-key-here"
```

## Usage

### Basic Usage

Scrape events from the default search (london, pop category):
```bash
python main.py
```

### Custom Search Query

```bash
python main.py --query "manchester" --category "5"
```

### Scrape Multiple Pages

```bash
python main.py --query "london" --pages 3
```

### Scrape a Specific Tour/Artist Page

```bash
python main.py --tour "/tour/lily-allen"
```

### Custom Output

```bash
python main.py --output "my_events.csv" --output-dir "results"
```

### Verbose Output

```bash
python main.py --verbose
```

## Output

The scraper exports event data to CSV with the following fields:

| Field | Description |
|-------|-------------|
| event_id | Unique event identifier |
| title | Event name |
| venue | Venue name |
| city | City where event takes place |
| date | Date of the event |
| time | Time of the event |
| status | Ticket availability (Available, Sold Out, etc.) |
| artist | Performing artist name |
| url | Direct link to event page |

## Project Structure

```
SeeTicketsScraper/
├── config.py          # Configuration settings
├── models.py          # Data models (Event, EventCollection)
├── utils.py           # Utility functions
├── scraper.py         # Main scraper logic
├── main.py            # CLI entry point
├── requirements.txt   # Python dependencies
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## API Rate Limits

This scraper uses ScrapingAnt API. Please note:
- **Free plan**: Limited to 1 concurrent request
- The scraper includes automatic delays between requests when scraping multiple pages

For higher concurrency, consider upgrading your ScrapingAnt plan.

## Category IDs

Common category IDs for filtering:
- `5` - Pop/Music
- `1` - Rock
- `2` - Dance and Clubs
- `3` - Theatre
- `6` - Comedy
- `7` - Sport

## Legal Disclaimer

This scraper is intended for educational and personal use only. Please:
- Respect See Tickets' Terms of Service
- Use reasonable request rates
- Do not use scraped data for commercial purposes without permission

## License

MIT License

## Author

Created with [ScrapingAnt](https://scrapingant.com/) - Web Scraping API
