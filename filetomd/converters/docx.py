# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""DOCX (Word) to Markdown converter - requires python-docx."""

import os
from typing import Any, List, Optional

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
    ConverterInfo,
    ConversionPriority,
)


class DOCXConverter(BaseConverter):
    """Convert DOCX (Word) files to Markdown - requires python-docx."""

    def get_info(self) -> ConverterInfo:
        return ConverterInfo(
            name="docx",
            description="DOCX to Markdown converter - extracts text, tables, lists, and images metadata",
            supported_formats=["docx", "doc"],
            output_format="markdown",
            priority=ConversionPriority.NORMAL,
            optional_dependencies=["python-docx"],
            version="1.0.0",
        )

    def is_available(self) -> bool:
        """Check if python-docx is available."""
        try:
            import docx  # noqa: F401
            return True
        except ImportError:
            return False

    def _extract_paragraph(self, paragraph) -> str:
        """Extract a paragraph as Markdown."""
        style_name = paragraph.style.name if paragraph.style else ""

        text = paragraph.text.strip()
        if not text:
            return ""

        # Handle headings
        if style_name and style_name.startswith("Heading"):
            try:
                level = int(style_name.replace("Heading ", "").strip())
                level = max(1, min(6, level))
                return f"{'#' * level} {text}\n\n"
            except ValueError:
                pass

        # Handle list items
        if "List" in style_name:
            return f"- {text}\n"

        # Handle block quotes
        if "Quote" in style_name:
            return f"> {text}\n\n"

        # Handle code
        if "Code" in style_name or style_name == "Source Code":
            return f"```\n{text}\n```\n\n"

        return f"{text}\n\n"

    def _extract_table(self, table) -> str:
        """Extract a table as Markdown."""
        rows = []
        for row in table.rows:
            cells = [cell.text.strip().replace("|", "\\|").replace("\n", " ") for cell in row.cells]
            rows.append(cells)

        if not rows:
            return ""

        lines = []
        for i, row in enumerate(rows):
            line = "| " + " | ".join(row) + " |"
            lines.append(line)
            if i == 0:
                sep = "| " + " | ".join(["---"] * len(row)) + " |"
                lines.append(sep)

        return "\n".join(lines) + "\n\n"

    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """Convert DOCX file to Markdown."""
        try:
            import docx
        except ImportError:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["python-docx is required for DOCX conversion. Install with: pip install python-docx"],
                source_format="docx",
            )

        if isinstance(input_data, str):
            filepath = input_data
        else:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["DOCXConverter requires a file path string"],
            )

        if not os.path.isfile(filepath):
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"File not found: {filepath}"],
            )

        try:
            doc = docx.Document(filepath)
        except Exception as e:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"Failed to open DOCX file: {str(e)}"],
                source_format="docx",
            )

        parts = []

        # Extract body elements in order
        for element in doc.element.body:
            from docx.oxml.ns import qn
            tag = element.tag.split("}")[-1] if "}" in element.tag else element.tag

            if tag == "p":
                # Find matching paragraph
                for para in doc.paragraphs:
                    if para._element is element:
                        parts.append(self._extract_paragraph(para))
                        break
            elif tag == "tbl":
                # Find matching table
                for table in doc.tables:
                    if table._element is element:
                        parts.append(self._extract_table(table))
                        break

        md_content = "".join(parts).strip() + "\n"

        # Clean up excessive blank lines
        import re
        md_content = re.sub(r"\n{3,}", "\n\n", md_content)

        return ConversionResult(
            status=ConversionStatus.SUCCESS,
            content=md_content,
            metadata={
                "paragraph_count": len(doc.paragraphs),
                "table_count": len(doc.tables),
                "section_count": len(doc.sections),
            },
            source_format="docx",
            target_format="markdown",
        )
