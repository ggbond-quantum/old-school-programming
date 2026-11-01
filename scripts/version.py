"""The one shipped OSP version for machines without pyproject.toml.

The repo reads ``pyproject.toml`` first; a frozen installer and an installed
runtime carry this constant because they ship ``scripts/`` without pyproject.
"""

VERSION = "0.2.0"
