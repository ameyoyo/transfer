"""
Constants used across Where's Waldo project files.
"""
# Imports

from dataclasses import dataclass
from typing import Optional


# Data Structures


@dataclass
class CodeSnippet:
    """
    'code_snippet' Representation.
    """
    name: str
    data: str


@dataclass
class Alias:
    """
    'general_aliases' Representation.
    """
    original: str
    modified: str
    attached_snippet_name: Optional[str] = None
    attached_snippet: Optional[CodeSnippet] = None


@dataclass
class FunctionAttached:
    """
    'function_attached_aliases' Representation.
    """
    function_name: str
    alias: Alias


@dataclass
class FileAttached:
    """
    'file_attached_aliases' Representation.
    """
    file_name: str
    alias: Alias
    function_name: Optional[str] = None


# Page Constants

DEFAULT_TAG_SUFFIX: str = '!'
ALIASES_SEPERATOR: str = ' ₪ '

# The different 'Data Collection' found within Where's Waldo yml file.
SUFFIXES_TAG: str = 'AllowedSuffixes'
ALIASES_TAG: str = 'Alias'
SNIPPETS_TAG: str = 'CodeSnippets'

# The different configs (entry names) found within Where's Waldo yml file.
ALLOWED_SUFFIXES_CONFIG: str = "allowed_suffixes"
GENERAL_ALIASES_CONFIG: str = "general_aliases"
FUNCTION_ATTACHED_ALIASES_CONFIG: str = "function_attached_aliases"
FILE_ATTACHED_ALIASES_CONFIG: str = "file_attached_aliases"
SNIPPETS_CONFIG: str = "code_snippets"


# Classes


class TaggedData:
    """
    Class to contain tagged data found inside the loaded yml file.
    Tagged data as such: !Tag
    """

    def __init__(self, tag, data):
        """
        Example of yml entry:  ' data_entry: !Tag "data" '
        :param tag: the '!Tag' in the example.
        :param data: the ' "data" ' in the example.
        """
        self.tag = tag
        self.data = data

    def __repr__(self):
        return f"TaggedData(tag='{self.tag}', data='{self.data}')"
