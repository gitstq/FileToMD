# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""Converter registry - manages and selects appropriate converters for each file type."""

import os
from typing import Dict, List, Optional, Type
from filetomd.core.base import BaseConverter, ConverterInfo, ConversionPriority


class ConverterRegistry:
    """
    Central registry for all file converters.
    Manages converter registration, lookup, and selection.
    """

    def __init__(self):
        self._converters: Dict[str, BaseConverter] = {}
        self._format_map: Dict[str, List[str]] = {}  # format -> converter names
        self._extension_map: Dict[str, str] = {}  # extension -> converter name

    def register(self, converter: BaseConverter) -> None:
        """
        Register a converter instance.

        Args:
            converter: A BaseConverter instance to register
        """
        info = converter.get_info()
        name = info.name

        if not converter.is_available():
            return

        self._converters[name] = converter

        # Map supported formats to this converter
        for fmt in info.supported_formats:
            fmt_lower = fmt.lower().lstrip(".")
            if fmt_lower not in self._format_map:
                self._format_map[fmt_lower] = []
            if name not in self._format_map[fmt_lower]:
                self._format_map[fmt_lower].append(name)

            # Also register as file extension
            if fmt_lower not in self._extension_map:
                self._extension_map[fmt_lower] = name

    def unregister(self, name: str) -> bool:
        """Unregister a converter by name."""
        if name in self._converters:
            converter = self._converters.pop(name)
            info = converter.get_info()
            for fmt in info.supported_formats:
                fmt_lower = fmt.lower().lstrip(".")
                if fmt_lower in self._format_map:
                    self._format_map[fmt_lower] = [
                        n for n in self._format_map[fmt_lower] if n != name
                    ]
                    if not self._format_map[fmt_lower]:
                        del self._format_map[fmt_lower]
                if fmt_lower in self._extension_map and self._extension_map[fmt_lower] == name:
                    del self._extension_map[fmt_lower]
            return True
        return False

    def get_converter(self, name: str) -> Optional[BaseConverter]:
        """Get a converter by name."""
        return self._converters.get(name)

    def get_converter_for_format(self, fmt: str) -> Optional[BaseConverter]:
        """
        Get the best converter for a given format.

        Args:
            fmt: File format or extension (e.g., "csv", ".csv", "xlsx")

        Returns:
            The best matching converter, or None if no converter is available
        """
        fmt_lower = fmt.lower().lstrip(".")

        # Direct extension lookup
        if fmt_lower in self._extension_map:
            name = self._extension_map[fmt_lower]
            return self._converters.get(name)

        # Format map lookup
        if fmt_lower in self._format_map:
            names = self._format_map[fmt_lower]
            if names:
                # Return the first available converter
                return self._converters.get(names[0])

        return None

    def get_converter_for_file(self, filepath: str) -> Optional[BaseConverter]:
        """
        Get the best converter for a given file path.

        Args:
            filepath: Path to the input file

        Returns:
            The best matching converter, or None if no converter is available
        """
        _, ext = os.path.splitext(filepath)
        return self.get_converter_for_format(ext)

    def list_converters(self) -> List[ConverterInfo]:
        """List all registered converters with their info."""
        return [c.get_info() for c in self._converters.values()]

    def list_supported_formats(self) -> Dict[str, List[str]]:
        """List all supported formats and their converters."""
        result = {}
        for fmt, names in sorted(self._format_map.items()):
            result[fmt] = names[:]
        return result

    def is_format_supported(self, fmt: str) -> bool:
        """Check if a format is supported."""
        fmt_lower = fmt.lower().lstrip(".")
        return fmt_lower in self._format_map or fmt_lower in self._extension_map

    @property
    def converter_count(self) -> int:
        """Number of registered converters."""
        return len(self._converters)

    @property
    def supported_extensions(self) -> List[str]:
        """List of all supported file extensions."""
        return sorted(set(
            list(self._extension_map.keys()) + list(self._format_map.keys())
        ))
