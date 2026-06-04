# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""CSV to Markdown table converter."""

import csv
import io
import os
from typing import Any, List, Optional

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
    ConverterInfo,
    ConversionPriority,
)
from filetomd.core.utils import read_file_safe


class CSVConverter(BaseConverter):
    """Convert CSV files to Markdown tables."""

    def get_info(self) -> ConverterInfo:
        return ConverterInfo(
            name="csv",
            description="CSV to Markdown table converter with delimiter auto-detection",
            supported_formats=["csv", "tsv"],
            output_format="markdown",
            priority=ConversionPriority.HIGH,
            version="1.0.0",
        )

    def _detect_delimiter(self, content: str) -> str:
        """Auto-detect CSV delimiter."""
        first_lines = "\n".join(content.split("\n")[:5])
        # Count potential delimiters
        tab_count = first_lines.count("\t")
        comma_count = first_lines.count(",")
        semicolon_count = first_lines.count(";")
        pipe_count = first_lines.count("|")

        counts = {
            "\t": tab_count,
            ",": comma_count,
            ";": semicolon_count,
            "|": pipe_count,
        }
        return max(counts, key=counts.get) if max(counts.values()) > 0 else ","

    def _escape_table_cell(self, text: str) -> str:
        """Escape special characters in table cell."""
        text = text.replace("|", "\\|")
        text = text.replace("\n", " ")
        text = text.replace("\r", "")
        return text.strip()

    def _rows_to_markdown_table(
        self,
        rows: List[List[str]],
        has_header: bool = True,
        max_rows: int = 0,
        max_cols: int = 0,
    ) -> str:
        """Convert rows to Markdown table string."""
        if not rows:
            return ""

        # Limit rows and columns
        display_rows = rows[:max_rows] if max_rows > 0 else rows
        if max_cols > 0:
            display_rows = [row[:max_cols] for row in display_rows]

        # Escape cells
        display_rows = [
            [self._escape_table_cell(cell) for cell in row]
            for row in display_rows
        ]

        # Calculate column widths
        col_count = max(len(row) for row in display_rows) if display_rows else 0
        col_widths = [0] * col_count
        for row in display_rows:
            for i, cell in enumerate(row):
                if i < col_count:
                    col_widths[i] = max(col_widths[i], len(cell))

        lines = []

        if has_header and len(display_rows) > 0:
            # Header row
            header = display_rows[0]
            # Pad header to match column count
            while len(header) < col_count:
                header.append(f"Column {len(header) + 1}")
            header_line = "| " + " | ".join(
                cell.ljust(col_widths[i]) if i < len(col_widths) else cell
                for i, cell in enumerate(header)
            ) + " |"
            lines.append(header_line)

            # Separator
            sep_line = "| " + " | ".join(
                "-" * (col_widths[i] if i < len(col_widths) else 3)
                for i in range(col_count)
            ) + " |"
            lines.append(sep_line)

            # Data rows
            for row in display_rows[1:]:
                # Pad row to match column count
                while len(row) < col_count:
                    row.append("")
                row_line = "| " + " | ".join(
                    cell.ljust(col_widths[i]) if i < len(col_widths) else cell
                    for i, cell in enumerate(row)
                ) + " |"
                lines.append(row_line)
        else:
            # No header - use row numbers as first column
            for idx, row in enumerate(display_rows):
                while len(row) < col_count:
                    row.append("")
                row_line = "| " + " | ".join(
                    cell.ljust(col_widths[i]) if i < len(col_widths) else cell
                    for i, cell in enumerate(row)
                ) + " |"
                lines.append(row_line)

        return "\n".join(lines)

    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """Convert CSV file to Markdown table."""
        config = kwargs.get("config")
        encoding = getattr(config, "encoding", "utf-8") if config else "utf-8"
        fallback = getattr(config, "encoding_fallback", "latin-1") if config else "latin-1"

        has_header = kwargs.get("has_header", True)
        max_rows = kwargs.get("max_rows", 0)
        max_cols = kwargs.get("max_cols", 0)

        if isinstance(input_data, str):
            filepath = input_data
        else:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["CSVConverter requires a file path string"],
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

        try:
            delimiter = self._detect_delimiter(content)
            reader = csv.reader(io.StringIO(content), delimiter=delimiter)
            rows = list(reader)
        except Exception as e:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"CSV parsing error: {str(e)}"],
            )

        if not rows:
            return ConversionResult(
                status=ConversionStatus.SUCCESS,
                content="<!-- Empty CSV file -->\n",
                metadata={"row_count": 0, "delimiter": delimiter},
                source_format="csv",
            )

        table_md = self._rows_to_markdown_table(rows, has_header, max_rows, max_cols)

        # Add metadata comment
        header = f"<!-- CSV: {len(rows)} rows, {len(rows[0]) if rows else 0} columns, delimiter='{delimiter}' -->\n\n"

        return ConversionResult(
            status=ConversionStatus.SUCCESS,
            content=header + table_md + "\n",
            metadata={
                "row_count": len(rows),
                "col_count": len(rows[0]) if rows else 0,
                "delimiter": delimiter,
                "encoding": actual_encoding,
            },
            source_format="csv",
            target_format="markdown",
        )
