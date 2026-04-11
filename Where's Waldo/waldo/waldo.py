"""
Description.
"""
# Imports

import asyncio
import difflib
import re

from pathlib import Path
from typing import Optional, List

from yml_handlers.yml_constants import Alias, FunctionAttached, FileAttached
from yml_handlers.yml_parser import YAMLParser
from yml_handlers.yml_reader import load_yml

# Data Structures

# Page Constants

WALDO_ALIASES_CONFIG_FILE = "aliases_config.yml"


# Classes


class Waldo:
    """
    Description.
    """

    def __init__(self, sources_path: str, output_path: Optional[str] = None,
                 configuration_file=WALDO_ALIASES_CONFIG_FILE):
        """
        :param sources_path:
        :param output_path:
        :param configuration_file:
        """
        self.sources_path: Path = Path(sources_path)
        self.output_path = self.sources_path if output_path is None else Path(output_path)

        # Loads Waldo's configurations out of the provided configurations file.
        self.waldo_aliases: Optional[List[Alias | FunctionAttached | FileAttached]] = None
        self.waldo_code_snippets = None
        self.waldo_allowed_suffixes = None
        self._load_waldo_configurations(configuration_file)

        # Mappings to differentiate between the aliases format collectives and their handlers.
        self.aliases_handlers_mappings = {
            Alias: self.general_alias_handler,
            FunctionAttached: self.function_attached_alias_handler,
            FileAttached: self.file_attached_alias_handler
        }

    def _load_waldo_configurations(self, configuration_file):
        """
        :param configuration_file:
        :return:
        """
        waldo_raw_configurations = load_yml(configuration_file)
        waldo_yml_parser = YAMLParser()
        asyncio.run(waldo_yml_parser.parse_yaml(waldo_raw_configurations))

        # Dumping loaded data.
        self.waldo_aliases = waldo_yml_parser.parsed_aliases
        self.waldo_code_snippets = waldo_yml_parser.parsed_code_snippets
        self.waldo_allowed_suffixes = waldo_yml_parser.parsed_allowed_files_suffixes

    def play(self):
        for alias in self.waldo_aliases:
            self.aliases_handlers_mappings[alias](alias)

    def general_alias_handler(self, alias: Alias):
        # Classify rather snippet is attached to the alias or not.
        if alias.attached_snippet is not None:
            # Instead of searching the attached snippet inside the given sources than replacing within them,
            # The alias would be replaced inside attached snippet and then the modified snippet would be placed
            # within the source essentially achieving the same result.
            modified_snippet_data: str = search_waldo(alias.attached_snippet.data, alias.original, alias.modified)

        else:
            pass

    def function_attached_alias_handler(self, alias: FunctionAttached):
        pass

    def file_attached_alias_handler(self, alias: FileAttached):
        pass

    def source_batch_replace(self, source_folder, destination_folder, search_text, replace_text,
                             file_name: Optional[str] = None):
        src_root = self.sources_path.resolve()
        dest_root = Path(destination_folder).resolve()

        # 1. SETUP & LOADING LOGIC
        # .rglob('*') finds every file and folder inside the source, recursively
        for file_path in src_root.rglob('*'):

            # We only want to process files, not the folders themselves
            if file_path.is_file() and file_path.suffix in self.waldo_allowed_suffixes:
                # Check if file name is specified if processed file name doesn't match continue.
                if file_name and file_path.name != file_name:
                    continue

                # Determine the relative path (e.g., 'subfolder/notes.txt')
                relative_path = file_path.relative_to(src_root)
                # Define the target path in the new directory
                target_path = dest_root / relative_path

                # Create the necessary subfolders in the destination
                target_path.parent.mkdir(parents=True, exist_ok=True)

                # --- LOADING DATA ---
                try:
                    # Using 'rb' then decoding handles some encoding hiccups better
                    data = file_path.read_bytes()
                    # Attempt to decode as utf-8; if it's a binary file (like an image), skip it
                    content = data.decode('utf-8')
                except (UnicodeDecodeError, Exception):
                    # If it's an image, PDF, or unknown encoding, we just copy it as-is
                    target_path.write_bytes(data)
                    print(f"Copied (binary/non-text): {relative_path}")
                    continue

                # --- SEARCHING & REPLACING DATA ---
                new_content = search_waldo(content, search_text, replace_text)

                # --- SAVING DATA ---
                target_path.write_text(new_content, encoding='utf-8')

                if content != new_content:
                    print(f"Modified and saved: {relative_path}")
                else:
                    print(f"Copied (no changes): {relative_path}")


# Functions


def search_waldo(source_text, search_text, replace_text, error_threshold=0.8):
    """
    Searches for a fuzzy match of search_text within source_text
    and replaces it with replace_text.
    """

    # 1. NORMALIZATION LOGIC
    # We create a "clean" version of the search text to help matching
    # but we will perform the actual replacement on the original source.
    def normalize(text):
        # Remove punctuation and extra whitespace, make lowercase
        return re.sub(r'[^\w\s]', '', text).lower().strip()

    search_norm = normalize(search_text)
    words = source_text.split()
    search_len = len(search_norm.split())

    # We'll work with a "sliding window" of words
    # If our search term is 3 words long, we check every 3-word chunk in the file
    best_match = None
    max_ratio = 0
    match_start_idx = -1
    match_end_idx = -1

    # 2. SEARCHING DATA (Sliding Window)
    for i in range(len(words) - search_len + 1):
        # Grab a window of words
        window_words = words[i: i + search_len]
        window_raw = " ".join(window_words)
        window_norm = normalize(window_raw)

        # Calculate similarity (0.0 to 1.0)
        ratio = difflib.SequenceMatcher(None, search_norm, window_norm).ratio()

        if ratio > max_ratio and ratio >= error_threshold:
            max_ratio = ratio
            # Find the actual character indices in the original source_text
            # This part is a bit tricky: we find where this window exists in the string
            # We use a regex or string find to get the span
            pattern = re.escape(window_raw[0]) + ".*?" + re.escape(window_raw[-1])
            match_obj = re.search(pattern, source_text, re.DOTALL)

            if match_obj:
                match_start_idx = source_text.find(window_raw)
                match_end_idx = match_start_idx + len(window_raw)

    # 3. REPLACING DATA
    if max_ratio >= error_threshold and match_start_idx != -1:
        print(f"Found match with {round(max_ratio * 100)}% accuracy.")
        new_text = (
                source_text[:match_start_idx] +
                replace_text +
                source_text[match_end_idx:]
        )
        return new_text

    return source_text
