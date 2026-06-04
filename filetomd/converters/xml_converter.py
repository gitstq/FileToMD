# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""XML to Markdown converter."""

import os
import re
import xml.etree.ElementTree as ET
from typing import Any, Optional
from xml.dom.minidom import parseString

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
    ConverterInfo,
    ConversionPriority,
)
from filetomd.core.utils import read_file_safe


class XMLConverter(BaseConverter):
    """Convert XML files to readable Markdown format."""

    def get_info(self) -> ConverterInfo:
        return ConverterInfo(
            name="xml",
            description="XML to Markdown converter with structure preservation",
            supported_formats=["xml", "svg", "xhtml", "rss", "atom", "sitemap", "xliff"],
            output_format="markdown",
            priority=ConversionPriority.NORMAL,
            version="1.0.0",
        )

    def _element_to_markdown(
        self,
        element: ET.Element,
        indent: int = 0,
        max_depth: int = 20,
    ) -> str:
        """Recursively convert XML element to Markdown."""
        if indent >= max_depth:
            return "  " * indent + "...\n"

        prefix = "  " * indent
        lines = []

        # Element tag as heading or bold
        tag = element.tag
        if "{" in tag:
            # Strip namespace
            tag = tag.split("}")[-1]

        # Attributes
        attrs = dict(element.attrib)
        attr_str = ""
        if attrs:
            attr_parts = [f'{k}="{v}"' for k, v in attrs.items()]
            attr_str = f" ({', '.join(attr_parts)})"

        # Text content
        text = (element.text or "").strip()
        tail = (element.tail or "").strip()

        children = list(element)

        if not children and text:
            # Leaf node with text
            lines.append(f"{prefix}- **<{tag}>{attr_str}**: {text}")
        elif not children:
            # Empty leaf node
            lines.append(f"{prefix}- **<{tag}>{attr_str}**")
        else:
            # Node with children
            if text:
                lines.append(f"{prefix}## {text}")
            else:
                lines.append(f"{prefix}### `<{tag}>{attr_str}`")

            for child in children:
                lines.append(self._element_to_markdown(child, indent + 1, max_depth))

        if tail:
            lines.append(f"{prefix}{tail}")

        return "\n".join(lines)

    def _xml_to_code_block(self, xml_content: str) -> str:
        """Pretty-print XML as a code block."""
        try:
            dom = parseString(xml_content)
            pretty = dom.toprettyxml(indent="  ")
            # Remove extra blank lines
            pretty = re.sub(r"\n\s*\n", "\n", pretty)
            return f"```xml\n{pretty}\n```\n"
        except Exception:
            return f"```xml\n{xml_content}\n```\n"

    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """Convert XML file to Markdown."""
        config = kwargs.get("config")
        encoding = getattr(config, "encoding", "utf-8") if config else "utf-8"
        fallback = getattr(config, "encoding_fallback", "latin-1") if config else "latin-1"

        format_mode = kwargs.get("format_mode", "auto")  # auto, tree, code
        max_depth = kwargs.get("max_depth", 20)

        if isinstance(input_data, str):
            filepath = input_data
        else:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["XMLConverter requires a file path string"],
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

        # Try parsing XML
        try:
            root = ET.fromstring(content)
        except ET.ParseError as e:
            # Fallback to code block
            md_content = self._xml_to_code_block(content)
            return ConversionResult(
                status=ConversionStatus.PARTIAL,
                content=md_content,
                warnings=[f"XML parsing error: {str(e)}. Outputting as code block."],
                metadata={"encoding": actual_encoding, "parsed": False},
                source_format="xml",
                target_format="markdown",
            )

        # Auto-detect format mode
        if format_mode == "auto":
            # Use tree for complex XML, code for simple ones
            element_count = len(list(root.iter()))
            if element_count <= 20:
                format_mode = "tree"
            else:
                format_mode = "code"

        if format_mode == "code":
            md_content = self._xml_to_code_block(content)
        else:
            md_content = self._element_to_markdown(root, indent=0, max_depth=max_depth) + "\n"

        # Count elements
        element_count = len(list(root.iter()))
        header = f"<!-- XML: {element_count} elements, root=<{root.tag}>, encoding={actual_encoding} -->\n\n"

        return ConversionResult(
            status=ConversionStatus.SUCCESS,
            content=header + md_content,
            metadata={
                "element_count": element_count,
                "root_tag": root.tag,
                "encoding": actual_encoding,
                "format_mode": format_mode,
            },
            source_format="xml",
            target_format="markdown",
        )
