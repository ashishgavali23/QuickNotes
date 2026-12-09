"""
Data models for QuickNotes.
Defines the Note model and serialization logic.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Any


@dataclass
class Note:
    """
    Note model representing a single note in the system.
    Uses dataclass for clean, Pythonic data handling.
    """
    id: Optional[int] = None
    title: str = ""
    content: str = ""
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert Note to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> 'Note':
        """Create Note instance from database row."""
        return cls(
            id=row['id'],
            title=row['title'],
            content=row['content'],
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )

    def validate(self) -> List[str]:
        """
        Validate note data.
        Returns list of error messages (empty if valid).
        """
        errors = []
        if not self.title or not self.title.strip():
            errors.append("Title is required")
        elif len(self.title) > 200:
            errors.append("Title must be 200 characters or less")

        if not self.content or not self.content.strip():
            errors.append("Content is required")
        elif len(self.content) > 10000:
            errors.append("Content must be 10000 characters or less")

        return errors


# Import sqlite3 for type hint
import sqlite3