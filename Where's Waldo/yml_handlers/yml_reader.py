"""
Implementation of a YAML file reader which includes Tags.
"""
# Imports

import os
import yaml
from pathlib import Path

from yml_handlers.yml_constants import DEFAULT_TAG_SUFFIX, TaggedData


# Functions

def tagged_constructor(loader, tag_suffix, node):
    """
    Constructor for YML tagged data loader.
    :param loader: The PyYAML Loader instance currently processing the document (e.g., yaml.SafeLoader).
    :param tag_suffix: Suffix which appears before the actual tag name.
    :param node: The YAML node which is being parsed (ScalarNode, SequenceNode, or MappingNode),
                 containing the raw data and metadata.
    :return: An interpreted Python object (in this case the 'TaggedData' class), representing the tagged content.
    """
    if isinstance(node, yaml.SequenceNode):
        value = loader.construct_sequence(node)
    elif isinstance(node, yaml.MappingNode):
        value = loader.construct_mapping(node)
    else:
        value = loader.construct_scalar(node)

    return TaggedData(tag_suffix, value)


# Sets '!' as the tags suffix.
yaml.SafeLoader.add_multi_constructor(DEFAULT_TAG_SUFFIX, tagged_constructor)


def load_yml(string_path: str):
    """
    Function to load a yml file, after the constructor was loaded and return its data.
    :param string_path: String path of the yml file.
    :return: The yml file data, or None if error occurred.
    """
    yml_file_path = Path(string_path)
    if os.path.exists(yml_file_path):
        with open(yml_file_path, "r", encoding="utf-8") as yml_file:
            return yaml.safe_load(yml_file)
    return None
