"""
Manual demonstration script for speaker_parser.py

Run this script to see speaker name extraction in action.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.parsers import parse_speaker_names
import json


def demo_speaker_parser():
    """Demonstrate speaker parser with various examples."""
    print("=" * 80)
    print("SPEAKER NAME PARSER DEMONSTRATION")
    print("=" * 80)
    print()

    # Real-world examples from Microsoft Forms
    examples = [
        "Sustainability Reporting (Francis Boels & Sofie Boddez)",
        "Praktijkgetuigenis auditcomité (Philip Maeyaert)",
        "De kwaliteit van het debat",
        "Board Dynamics (John Doe, Jane Smith en Bob Johnson)",
        "Corporate Governance (Alice Cooper and Bob Dylan)",
        "Risk Management (Charlie Brown & Lucy van Pelt, Snoopy)",
        "Session Title ()",
        "Multiple Delimiters (A & B, C en D and E)",
        "",
        None,
    ]

    for i, example in enumerate(examples, 1):
        print(f"Example {i}: {repr(example)}")
        print("-" * 80)

        result = parse_speaker_names(example)

        print(json.dumps(result, indent=2, ensure_ascii=False))
        print()


if __name__ == "__main__":
    demo_speaker_parser()
