"""
YAML file parser per the Where's Waldo yml format.
"""
# Imports

import asyncio

from typing import Any, Dict, List

from yml_handlers.yml_constants import TaggedData, ALIASES_SEPERATOR, \
    ALIASES_TAG, SNIPPETS_TAG, \
    FILE_ATTACHED_ALIASES_CONFIG, FUNCTION_ATTACHED_ALIASES_CONFIG, GENERAL_ALIASES_CONFIG, \
    Alias, FileAttached, FunctionAttached, CodeSnippet, SUFFIXES_TAG


# Data Structures


class UniversalSet:
    # Will return true for every 'in' statement.
    def __contains__(self, item):
        return True


# Classes


class YAMLParser:
    """
    Class which is used to parse Where's Waldo yml file format.
    """

    def __init__(self):
        # Class Mappings
        self.alias_seperator: str = ALIASES_SEPERATOR

        # Mappings to differentiate between the data collections within the yml file.
        self.tag_function_mappings = {
            SUFFIXES_TAG: self.parse_allowed_files_suffixes,
            ALIASES_TAG: self.parse_aliases,
            SNIPPETS_TAG: self.parse_code_snippets
        }
        # Mappings to differentiate between the aliases format collectives.
        self.aliases_function_mappings = {
            GENERAL_ALIASES_CONFIG: self.parse_general_aliases,
            FUNCTION_ATTACHED_ALIASES_CONFIG: self.parse_function_attached_aliases,
            FILE_ATTACHED_ALIASES_CONFIG: self.parse_file_attached_aliases
        }

        # Output data
        self.parsed_allowed_files_suffixes: List[str] | UniversalSet = []
        self.parsed_code_snippets: List[CodeSnippet] = []
        self.parsed_aliases: List[Alias | FunctionAttached | FileAttached] = []

    async def parse_yaml(self, loaded_yaml: Dict[TaggedData, Any]):
        """
        Iterates through the different data collections within the yml file (The different Tags).
        :param loaded_yaml: Where's Waldo yml file which was loaded using 'yml_reader.load_yml'.
        """
        tasks = []

        for key, data in loaded_yaml.items():
            entry_tag: str = key.tag
            entry_type: str = key.data

            current_task = self.tag_function_mappings[entry_tag](entry_type, data)
            tasks.append(current_task)

        # Parse and wait for code-snippets and aliases to return.
        await asyncio.gather(*tasks)

    async def parse_allowed_files_suffixes(self, entry_type: str, allowed_suffixes: List[str]):
        """
        Saves the allowed_suffixes data within the Parser object.
        :param entry_type: Actual yml config "allowed_suffixes" - redundant.
        :param allowed_suffixes: List of str representations of file suffixes with or without the '.' .
        """
        allowed_suffixes = [suffix.lower() if suffix[0] == '.' else '.' + suffix.lower() for suffix in allowed_suffixes]
        allowed_suffixes = _wrap_as_list(list(set(allowed_suffixes)))

        if allowed_suffixes == [None] or allowed_suffixes == []:
            allowed_suffixes = UniversalSet()

        self.parsed_allowed_files_suffixes = allowed_suffixes

    async def parse_code_snippets(self, entry_type: str, code_snippets):
        """
        Parses the code_snippets data collection within the Where's Waldo yml file.
        :param entry_type: Actual yml config "code_snippets" - redundant.
        :param code_snippets: List of code snippets to parse.
        """
        # Parse each code snippet within the list, Each code snippet is saved within a dictionary because of the yml layout.
        for code_snippet in code_snippets:
            # Only one code snippet per dictionary.
            snippet_name, snippet_data = next(iter(code_snippet.items()))
            self.parsed_code_snippets.append(CodeSnippet(name=snippet_name, data=snippet_data))

    async def _parse_alias(self, alias: str) -> List[str]:
        """
        Cuts alias to original and modified.
        :param alias: Parameter of form: "original_line ₪ modified_line".
        :return: Separated original_line, modified_line
        """
        return alias.split(self.alias_seperator)

    async def parse_aliases(self, entry_type: str, aliases) -> None:
        """
        Redirects each alias data collection to its proper parsing function.
        :param entry_type: Actual yml config "general_aliases", "function_attached_aliases" or "file_attached_aliases",
                           Used for the redirection process.
        :param aliases: List of alias data to parse.
        """
        self.parsed_aliases.extend(await self.aliases_function_mappings[entry_type](aliases))

    async def parse_general_aliases(self, general_aliases) -> List[Alias]:
        """
        Parses aliases of type general_aliases.
        :param general_aliases: Aliases to parse, format mentioned along the function.
        :return: The parsed aliases.
        """
        # Wrapping in case only one item was provided.
        general_aliases = _wrap_as_list(general_aliases)
        parsed_aliases: List[Alias] = []

        for alias in general_aliases:
            # Parsing alias of type 'TaggedData' (TaggedData(tag='snippet_name', data='original ₪ modified')).
            if isinstance(alias, TaggedData):
                original, modified = await self._parse_alias(alias.data)
                parsed_aliases.append(Alias(original, modified, attached_snippet_name=alias.tag))
            # Parsing alias of type 'str' ("original ₪ modified").
            elif isinstance(alias, str):
                original, modified = await self._parse_alias(alias)
                parsed_aliases.append(Alias(original, modified))

        return parsed_aliases

    async def parse_function_attached_aliases(self, function_attached_aliases) -> List[FunctionAttached]:
        """
        Parses aliases of type function_attached_aliases.
        :param function_attached_aliases: Aliases to parse, format mentioned along the function.
        :return: The parsed aliases.
        """
        # Wrapping in case only one item was provided.
        function_attached_aliases = _wrap_as_list(function_attached_aliases)
        parsed_function_attached_aliases: List[FunctionAttached] = []

        for function_attached_alias in function_attached_aliases:
            for function_name, aliases in function_attached_alias.items():
                parsed_aliases = await self.parse_general_aliases(aliases)
                for alias in parsed_aliases:
                    parsed_function_attached_aliases.append(FunctionAttached(function_name, alias))

        return parsed_function_attached_aliases

    async def parse_file_attached_aliases(self, file_attached_aliases) -> List[FileAttached]:
        """
        Parses aliases of type file_attached_aliases.
        :param file_attached_aliases: Aliases to parse, format mentioned along the function.
        :return: The parsed aliases.
        """
        # Wrapping in case only one item was provided.
        file_attached_aliases = _wrap_as_list(file_attached_aliases)
        parsed_file_attached_aliases: List[FileAttached] = []

        for file_attached_alias in file_attached_aliases:
            for file_name, aliases in file_attached_alias.items():
                # Could be either 'function-attached' or a 'general-alias'.
                for alias in aliases:
                    # Parsing aliases of type 'FunctionAttached':
                    # ({'function_name': ['original ₪ modified', ...] | 'original ₪ modified'}).
                    if isinstance(alias, Dict):
                        for parsed_alias in await self.parse_function_attached_aliases(alias):
                            parsed_file_attached_aliases.append(FileAttached(file_name,
                                                                             parsed_alias.alias,
                                                                             parsed_alias.function_name))
                    # Parsing aliases of type 'str' ("original ₪ modified").
                    elif isinstance(alias, str):
                        for parsed_alias in await self.parse_general_aliases(alias):
                            parsed_file_attached_aliases.append(FileAttached(file_name, parsed_alias))

        return parsed_file_attached_aliases


# Functions


def _wrap_as_list(data: List[Any] | Any) -> List[Any]:
    """
    Wraps the given data within a list if a list wasn't already provided.
    :param data: Data to wrap.
    :return: Wrapped data.
    """
    return data if isinstance(data, List) else [data]
