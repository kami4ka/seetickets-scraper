"""Data models for See Tickets scraper."""
import csv
import os
from dataclasses import dataclass, field, asdict
from typing import List, Optional


@dataclass
class Event:
    """Represents a single event from See Tickets."""

    event_id: str
    title: str
    venue: str
    city: str
    date: str
    time: str
    status: str
    artist: str
    url: str

    def to_dict(self) -> dict:
        """Convert event to dictionary."""
        return asdict(self)


@dataclass
class EventCollection:
    """Collection of events with export capabilities."""

    events: List[Event] = field(default_factory=list)

    def add_event(self, event: Event) -> None:
        """Add an event to the collection."""
        self.events.append(event)

    def add_events(self, events: List[Event]) -> None:
        """Add multiple events to the collection."""
        self.events.extend(events)

    def __len__(self) -> int:
        """Return the number of events in the collection."""
        return len(self.events)

    def to_csv(self, filepath: str) -> str:
        """
        Export events to CSV file.

        Args:
            filepath: Path to the output CSV file

        Returns:
            Path to the created CSV file
        """
        if not self.events:
            return filepath

        # Ensure output directory exists
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)

        fieldnames = [
            "event_id",
            "title",
            "venue",
            "city",
            "date",
            "time",
            "status",
            "artist",
            "url",
        ]

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for event in self.events:
                writer.writerow(event.to_dict())

        return filepath

    def get_unique_venues(self) -> List[str]:
        """Get list of unique venues."""
        return list(set(event.venue for event in self.events if event.venue))

    def get_unique_cities(self) -> List[str]:
        """Get list of unique cities."""
        return list(set(event.city for event in self.events if event.city))

    def filter_by_status(self, status: str) -> "EventCollection":
        """Filter events by status."""
        filtered = EventCollection()
        for event in self.events:
            if event.status.lower() == status.lower():
                filtered.add_event(event)
        return filtered
