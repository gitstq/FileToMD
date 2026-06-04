# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""PDF to Markdown converter - requires PyMuPDF (fitz)."""

import os
from typing import Any, List, Optional

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
    ConverterInfo,
    ConversionPriority,
)


class PDFConverter(BaseConverter):
    """Convert PDF files to Markdown text - requires PyMuPDF."""

    def get_info(self) -> ConverterInfo:
        return ConverterInfo(
            name="pdf",
            description="PDF to Markdown converter - extracts text with structure preservation",
            supported_formats=["pdf"],
            output_format="markdown",
            priority=ConversionPriority.NORMAL,
            optional_dependencies=["PyMuPDF"],
            version="1.0.0",
        )

    def is_available(self) -> bool:
        """Check if PyMuPDF is available."""
        try:
            import fitz  # noqa: F401
            return True
        except ImportError:
            return False

    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """Convert PDF file to Markdown."""
        try:
            import fitz
        except ImportError:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["PyMuPDF is required for PDF conversion. Install with: pip install PyMuPDF"],
                source_format="pdf",
            )

        if isinstance(input_data, str):
            filepath = input_data
        else:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["PDFConverter requires a file path string"],
            )

        if not os.path.isfile(filepath):
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"File not found: {filepath}"],
            )

        max_pages = kwargs.get("max_pages", 0)
        extract_images = kwargs.get("extract_images", False)

        try:
            doc = fitz.open(filepath)
        except Exception as e:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"Failed to open PDF file: {str(e)}"],
                source_format="pdf",
            )

        parts = []
        total_pages = len(doc)

        for page_num in range(total_pages):
            if max_pages > 0 and page_num >= max_pages:
                parts.append(f"\n> *... +{total_pages - max_pages} more pages*\n")
                break

            page = doc[page_num]
            parts.append(f"\n<!-- Page {page_num + 1} -->\n")

            # Extract text with layout preservation
            text = page.get_text("text")
            if text.strip():
                # Clean up text
                lines = text.split("\n")
                cleaned_lines = []
                for line in lines:
                    line = line.strip()
                    if line:
                        cleaned_lines.append(line)

                if cleaned_lines:
                    parts.append("\n".join(cleaned_lines))
                    parts.append("\n")

            # Extract images info
            if extract_images:
                images = page.get_images(full=True)
                if images:
                    parts.append(f"\n**Images on this page**: {len(images)}\n")

        doc.close()

        md_content = "".join(parts).strip() + "\n"

        # Clean up excessive blank lines
        import re
        md_content = re.sub(r"\n{3,}", "\n\n", md_content)

        return ConversionResult(
            status=ConversionStatus.SUCCESS,
            content=md_content,
            metadata={
                "page_count": total_pages,
                "title": doc.metadata.get("title", "") if hasattr(doc, "metadata") else "",
                "author": doc.metadata.get("author", "") if hasattr(doc, "metadata") else "",
            },
            source_format="pdf",
            target_format="markdown",
        )
