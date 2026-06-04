# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""Markdown processor - clean, normalize and enhance Markdown files."""

import os
import re
from typing import Any, Optional

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
    ConverterInfo,
    ConversionPriority,
)
from filetomd.core.utils import read_file_safe


class MarkdownConverter(BaseConverter):
    """Process and normalize Markdown files."""

    def get_info(self) -> ConverterInfo:
        return ConverterInfo(
            name="markdown",
            description="Markdown processor - normalize, clean and enhance Markdown files",
            supported_formats=["md", "markdown", "mdx", "rmd", "rst"],
            output_format="markdown",
            priority=ConversionPriority.HIGH,
            version="1.0.0",
        )

    def _normalize_headings(self, content: str, style: str = "atx") -> str:
        """Normalize heading styles."""
        lines = content.split("\n")
        result = []

        i = 0
        while i < len(lines):
            line = lines[i]

            # Convert setext-style headings to ATX
            if style == "atx" and i + 1 < len(lines):
                next_line = lines[i + 1]
                if re.match(r"^[=]{3,}\s*$", next_line):
                    result.append(f"# {line.strip()}")
                    i += 2
                    continue
                elif re.match(r"^[-]{3,}\s*$", next_line):
                    result.append(f"## {line.strip()}")
                    i += 2
                    continue

            result.append(line)
            i += 1

        return "\n".join(result)

    def _normalize_line_endings(self, content: str) -> str:
        """Normalize line endings to LF."""
        return content.replace("\r\n", "\n").replace("\r", "\n")

    def _clean_trailing_whitespace(self, content: str) -> str:
        """Remove trailing whitespace from lines."""
        lines = content.split("\n")
        return "\n".join(line.rstrip() for line in lines)

    def _ensure_final_newline(self, content: str) -> str:
        """Ensure file ends with a single newline."""
        return content.rstrip("\n") + "\n"

    def _normalize_blank_lines(self, content: str, max_consecutive: int = 2) -> str:
        """Limit consecutive blank lines."""
        return re.sub(r"\n{3,}", "\n" * (max_consecutive + 1), content)

    def _add_front_matter(
        self,
        content: str,
        metadata: dict,
    ) -> str:
        """Add YAML front matter to Markdown."""
        if not metadata:
            return content

        lines = ["---"]
        for key, value in metadata.items():
            if isinstance(value, str):
                lines.append(f'{key}: "{value}"')
            elif isinstance(value, list):
                lines.append(f"{key}:")
                for item in value:
                    lines.append(f"  - {item}")
            elif isinstance(value, bool):
                lines.append(f"{key}: {str(value).lower()}")
            else:
                lines.append(f"{key}: {value}")
        lines.append("---")
        lines.append("")

        return "\n".join(lines) + content

    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """Process and normalize Markdown file."""
        config = kwargs.get("config")
        encoding = getattr(config, "encoding", "utf-8") if config else "utf-8"
        fallback = getattr(config, "encoding_fallback", "latin-1") if config else "latin-1"
        heading_style = getattr(config, "heading_style", "atx") if config else "atx"

        normalize = kwargs.get("normalize", True)
        add_front_matter = kwargs.get("add_front_matter", False)

        if isinstance(input_data, str):
            filepath = input_data
        else:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["MarkdownConverter requires a file path string"],
            )

        if not os.path.isfile(filepath):
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"File not found: {filepath}"],
            )

        try:
            content, actual_encoding = read_file_safe(filepath, encoding, fallback)
        except Exception as e:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"Failed to read file: {str(e)}"],
            )

        original_content = content

        if normalize:
            content = self._normalize_line_endings(content)
            content = self._clean_trailing_whitespace(content)
            content = self._normalize_headings(content, heading_style)
            content = self._normalize_blank_lines(content)
            content = self._ensure_final_newline(content)

        if add_front_matter:
            ext = os.path.splitext(filepath)[1].lower().lstrip(".")
            metadata = {
                "source": os.path.basename(filepath),
                "format": ext,
            }
            content = self._add_front_matter(content, metadata)

        changes = []
        if content != original_content:
            changes.append("Normalized formatting")

        return ConversionResult(
            status=ConversionStatus.SUCCESS,
            content=content,
            metadata={
                "encoding": actual_encoding,
                "normalized": normalize,
                "changes": changes,
                "line_count": content.count("\n") + 1,
                "char_count": len(content),
            },
            source_format="markdown",
            target_format="markdown",
        )
