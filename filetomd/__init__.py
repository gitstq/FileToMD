# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

__version__ = "1.0.0"
__author__ = "BlueEagle Team"
__description__ = "Lightweight, plugin-based file-to-Markdown conversion engine with zero core dependencies"

from filetomd.core.engine import ConversionEngine
from filetomd.core.registry import ConverterRegistry
from filetomd.config import FileToMDConfig

__all__ = ["ConversionEngine", "ConverterRegistry", "FileToMDConfig"]
