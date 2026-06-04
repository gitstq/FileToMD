# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""Plugin manager - discovers and loads custom converters from plugin directories."""

import importlib.util
import os
import sys
from typing import List, Optional, Type

from filetomd.core.base import BaseConverter


class PluginManager:
    """
    Discovers and loads custom converter plugins from specified directories.

    Plugin files should be Python modules that contain BaseConverter subclasses.
    The manager will auto-discover and register all valid converters.
    """

    def __init__(self, plugin_dirs: Optional[List[str]] = None):
        self.plugin_dirs = plugin_dirs or ["./plugins"]
        self._loaded_plugins: List[str] = []

    def discover_plugins(self) -> List[str]:
        """
        Scan plugin directories for Python files.

        Returns:
            List of discovered plugin file paths
        """
        plugins = []
        for plugin_dir in self.plugin_dirs:
            if not os.path.isdir(plugin_dir):
                continue
            for filename in os.listdir(plugin_dir):
                if filename.endswith(".py") and not filename.startswith("_"):
                    filepath = os.path.join(plugin_dir, filename)
                    if os.path.isfile(filepath):
                        plugins.append(filepath)
        return plugins

    def load_plugin(self, filepath: str) -> List[BaseConverter]:
        """
        Load a single plugin file and extract BaseConverter subclasses.

        Args:
            filepath: Path to the plugin Python file

        Returns:
            List of instantiated converters from the plugin
        """
        converters = []
        module_name = os.path.splitext(os.path.basename(filepath))[0]

        try:
            spec = importlib.util.spec_from_file_location(
                f"filetomd_plugins.{module_name}", filepath
            )
            if spec is None or spec.loader is None:
                return converters

            module = importlib.util.module_from_spec(spec)
            sys.modules[f"filetomd_plugins.{module_name}"] = module
            spec.loader.exec_module(module)

            # Find BaseConverter subclasses
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (
                    isinstance(attr, type)
                    and issubclass(attr, BaseConverter)
                    and attr is not BaseConverter
                ):
                    try:
                        instance = attr()
                        if instance.is_available():
                            converters.append(instance)
                    except Exception:
                        continue

            self._loaded_plugins.append(filepath)

        except Exception:
            pass

        return converters

    def load_all_plugins(self) -> List[BaseConverter]:
        """
        Discover and load all plugins from configured directories.

        Returns:
            List of all loaded converter instances
        """
        all_converters = []
        plugin_files = self.discover_plugins()

        for filepath in plugin_files:
            converters = self.load_plugin(filepath)
            all_converters.extend(converters)

        return all_converters

    @property
    def loaded_plugins(self) -> List[str]:
        """List of successfully loaded plugin file paths."""
        return self._loaded_plugins[:]
