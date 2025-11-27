"""
Parsers package for Microsoft Forms data processing.

This package contains modules for parsing Excel/CSV exports,
detecting question types, and extracting speaker information.
"""

from .excel_parser import parse_excel_file
from .speaker_parser import parse_speaker_names

__all__ = ['parse_excel_file', 'parse_speaker_names']
