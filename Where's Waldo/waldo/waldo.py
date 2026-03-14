"""
Description.
"""
# Imports

from typing import Optional


# Data Structures

# Page Constants

# Classes


class Waldo:
    """
    Description.
    """
    def __init__(self, sources_path: str, output_path: Optional[str] = None):
        """
        :param sources_path:
        :param output_path:
        """
        self.sources_path = sources_path
        self.output_path = sources_path if output_path is None else output_path

# Functions
