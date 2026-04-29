"""
Data models for AI Academic Assistant.
"""
from dataclasses import dataclass
from typing import List


@dataclass
class Topic:
    """Represents a topic extracted from course material."""
    title: str
    description: str
    summary: str
    explain: str

@dataclass
class CourseMaterial:
    """Represents course material with extracted topics."""
    title: str
    file_path: str
    file_type: str
    topics: List[Topic]
