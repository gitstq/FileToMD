# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""Core conversion engine - orchestrates the file-to-Markdown conversion process."""

import os
import time
from typing import List, Optional, Dict, Any, Union
from pathlib import Path

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
)
from filetomd.core.registry import ConverterRegistry
from filetomd.core.utils import (
    Timer,
    ensure_output_dir,
    generate_output_path,
    get_file_size,
    format_file_size,
)
from filetomd.config import FileToMDConfig


class ConversionEngine:
    """
    Main conversion engine that orchestrates file-to-Markdown conversions.
    Supports single file, batch, and recursive directory conversions.
    """

    def __init__(self, config: Optional[FileToMDConfig] = None):
        self.config = config or FileToMDConfig()
        self.registry = ConverterRegistry()
        self._results: List[ConversionResult] = []

    def register_converter(self, converter: BaseConverter) -> None:
        """Register a converter with the engine."""
        self.registry.register(converter)

    def register_builtin_converters(self) -> None:
        """Register all built-in converters."""
        from filetomd.converters.text import TextConverter
        from filetomd.converters.csv_converter import CSVConverter
        from filetomd.converters.json_converter import JSONConverter
        from filetomd.converters.xml_converter import XMLConverter
        from filetomd.converters.markdown import MarkdownConverter
        from filetomd.converters.html import HTMLConverter

        # Core converters (zero dependencies)
        self.register_converter(TextConverter())
        self.register_converter(CSVConverter())
        self.register_converter(JSONConverter())
        self.register_converter(XMLConverter())
        self.register_converter(MarkdownConverter())
        self.register_converter(HTMLConverter())

        # Optional converters (may have dependencies)
        try:
            from filetomd.converters.docx import DOCXConverter
            self.register_converter(DOCXConverter())
        except ImportError:
            pass

        try:
            from filetomd.converters.xlsx import XLSXConverter
            self.register_converter(XLSXConverter())
        except ImportError:
            pass

        try:
            from filetomd.converters.pdf import PDFConverter
            self.register_converter(PDFConverter())
        except ImportError:
            pass

    def convert_file(
        self,
        input_path: str,
        output_path: Optional[str] = None,
        **kwargs,
    ) -> ConversionResult:
        """
        Convert a single file to Markdown.

        Args:
            input_path: Path to the input file
            output_path: Optional output path (auto-generated if not provided)
            **kwargs: Additional conversion options

        Returns:
            ConversionResult with status and content
        """
        input_path = os.path.abspath(input_path)

        # Validate input file exists
        if not os.path.isfile(input_path):
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"Input file not found: {input_path}"],
                source_format=os.path.splitext(input_path)[1],
            )

        # Check file size
        file_size = get_file_size(input_path)
        max_size = self.config.max_file_size_mb * 1024 * 1024
        if file_size > max_size:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"File too large: {format_file_size(file_size)} exceeds {self.config.max_file_size_mb}MB limit"],
                source_format=os.path.splitext(input_path)[1],
            )

        # Find appropriate converter
        converter = self.registry.get_converter_for_file(input_path)
        if converter is None:
            ext = os.path.splitext(input_path)[1]
            return ConversionResult(
                status=ConversionStatus.UNSUPPORTED,
                errors=[f"No converter available for format: {ext}"],
                source_format=ext,
            )

        # Perform conversion
        with Timer() as timer:
            try:
                result = converter.convert_file(input_path, config=self.config, **kwargs)
            except Exception as e:
                result = ConversionResult(
                    status=ConversionStatus.FAILED,
                    errors=[f"Conversion error: {str(e)}"],
                    source_format=os.path.splitext(input_path)[1],
                )

        result.processing_time_ms = timer.elapsed_ms

        # Save output if conversion was successful
        if result.is_success and result.content:
            if output_path is None:
                output_path = generate_output_path(
                    input_path,
                    self.config.output_dir,
                    self.config.output_extension,
                    self.config.preserve_filename,
                )

            ensure_output_dir(os.path.dirname(output_path) or self.config.output_dir)

            try:
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(result.content)
                result.output_path = output_path
            except Exception as e:
                result.status = ConversionStatus.PARTIAL
                result.errors.append(f"Failed to write output: {str(e)}")

        result.metadata["input_path"] = input_path
        result.metadata["file_size"] = file_size

        self._results.append(result)
        return result

    def convert_files(
        self,
        input_paths: List[str],
        output_dir: Optional[str] = None,
        **kwargs,
    ) -> List[ConversionResult]:
        """
        Convert multiple files to Markdown.

        Args:
            input_paths: List of input file paths
            output_dir: Optional output directory
            **kwargs: Additional conversion options

        Returns:
            List of ConversionResults
        """
        if output_dir:
            self.config.output_dir = output_dir

        results = []
        for path in input_paths:
            result = self.convert_file(path, **kwargs)
            results.append(result)
        return results

    def convert_directory(
        self,
        input_dir: str,
        output_dir: Optional[str] = None,
        recursive: Optional[bool] = None,
        **kwargs,
    ) -> List[ConversionResult]:
        """
        Convert all supported files in a directory.

        Args:
            input_dir: Path to the input directory
            output_dir: Optional output directory
            recursive: Whether to recurse into subdirectories
            **kwargs: Additional conversion options

        Returns:
            List of ConversionResults
        """
        input_dir = os.path.abspath(input_dir)
        if not os.path.isdir(input_dir):
            return [ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"Input directory not found: {input_dir}"],
            )]

        if output_dir:
            self.config.output_dir = output_dir
        if recursive is not None:
            self.config.recursive = recursive

        supported_exts = set(self.registry.supported_extensions)
        results = []

        if self.config.recursive:
            for root, dirs, files in os.walk(input_dir):
                for filename in files:
                    ext = os.path.splitext(filename)[1].lower().lstrip(".")
                    if ext in supported_exts:
                        filepath = os.path.join(root, filename)
                        # Maintain directory structure in output
                        rel_path = os.path.relpath(filepath, input_dir)
                        out_path = os.path.join(
                            self.config.output_dir,
                            os.path.splitext(rel_path)[0] + self.config.output_extension,
                        )
                        result = self.convert_file(filepath, output_path=out_path, **kwargs)
                        results.append(result)
        else:
            for filename in os.listdir(input_dir):
                filepath = os.path.join(input_dir, filename)
                if os.path.isfile(filepath):
                    ext = os.path.splitext(filename)[1].lower().lstrip(".")
                    if ext in supported_exts:
                        result = self.convert_file(filepath, **kwargs)
                        results.append(result)

        return results

    def get_supported_formats(self) -> Dict[str, List[str]]:
        """Get all supported formats and their converters."""
        return self.registry.list_supported_formats()

    def get_conversion_summary(self) -> Dict[str, Any]:
        """Get summary of all conversion results."""
        total = len(self._results)
        success = sum(1 for r in self._results if r.is_success)
        failed = sum(1 for r in self._results if r.status == ConversionStatus.FAILED)
        partial = sum(1 for r in self._results if r.status == ConversionStatus.PARTIAL)
        skipped = sum(1 for r in self._results if r.status == ConversionStatus.SKIPPED)
        unsupported = sum(1 for r in self._results if r.status == ConversionStatus.UNSUPPORTED)

        total_time = sum(r.processing_time_ms for r in self._results)

        return {
            "total_files": total,
            "successful": success,
            "failed": failed,
            "partial": partial,
            "skipped": skipped,
            "unsupported": unsupported,
            "total_processing_time_ms": round(total_time, 2),
            "success_rate": f"{(success / total * 100):.1f}%" if total > 0 else "N/A",
        }

    def clear_results(self) -> None:
        """Clear all stored conversion results."""
        self._results.clear()
