# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""XLSX (Excel) to Markdown converter - requires openpyxl."""

import os
from typing import Any, List, Optional

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
    ConverterInfo,
    ConversionPriority,
)


class XLSXConverter(BaseConverter):
    """Convert XLSX (Excel) files to Markdown tables - requires openpyxl."""

    def get_info(self) -> ConverterInfo:
        return ConverterInfo(
            name="xlsx",
            description="XLSX to Markdown converter - extracts sheets as Markdown tables",
            supported_formats=["xlsx", "xls"],
            output_format="markdown",
            priority=ConversionPriority.NORMAL,
            optional_dependencies=["openpyxl"],
            version="1.0.0",
        )

    def is_available(self) -> bool:
        """Check if openpyxl is available."""
        try:
            import openpyxl  # noqa: F401
            return True
        except ImportError:
            return False

    def _sheet_to_markdown(self, sheet, max_rows: int = 0, max_cols: int = 0) -> str:
        """Convert an Excel sheet to Markdown table."""
        rows = []
        for row in sheet.iter_rows(values_only=True):
            cells = []
            for cell in row:
                val = str(cell) if cell is not None else ""
                val = val.replace("|", "\\|").replace("\n", " ").strip()
                cells.append(val)
            if any(cells):  # Skip completely empty rows
                rows.append(cells)

        if not rows:
            return ""

        # Apply limits
        if max_cols > 0:
            rows = [row[:max_cols] for row in rows]
        if max_rows > 0:
            rows = rows[:max_rows]

        # Normalize column count
        max_col_count = max(len(row) for row in rows) if rows else 0
        for row in rows:
            while len(row) < max_col_count:
                row.append("")

        lines = []
        for i, row in enumerate(rows):
            line = "| " + " | ".join(row) + " |"
            lines.append(line)
            if i == 0:
                sep = "| " + " | ".join(["---"] * max_col_count) + " |"
                lines.append(sep)

        return "\n".join(lines)

    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """Convert XLSX file to Markdown."""
        try:
            import openpyxl
        except ImportError:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["openpyxl is required for XLSX conversion. Install with: pip install openpyxl"],
                source_format="xlsx",
            )

        if isinstance(input_data, str):
            filepath = input_data
        else:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["XLSXConverter requires a file path string"],
            )

        if not os.path.isfile(filepath):
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"File not found: {filepath}"],
            )

        max_rows = kwargs.get("max_rows", 0)
        max_cols = kwargs.get("max_cols", 0)
        sheet_names = kwargs.get("sheet_names", None)

        try:
            wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
        except Exception as e:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"Failed to open XLSX file: {str(e)}"],
                source_format="xlsx",
            )

        parts = []
        sheet_names_list = wb.sheetnames

        for sheet_name in sheet_names_list:
            if sheet_names and sheet_name not in sheet_names:
                continue

            sheet = wb[sheet_name]
            parts.append(f"## Sheet: {sheet_name}\n")
            table_md = self._sheet_to_markdown(sheet, max_rows, max_cols)
            if table_md:
                parts.append(table_md)
            else:
                parts.append("*Empty sheet*\n")
            parts.append("\n")

        wb.close()

        md_content = "".join(parts).strip() + "\n"

        return ConversionResult(
            status=ConversionStatus.SUCCESS,
            content=md_content,
            metadata={
                "sheet_count": len(sheet_names_list),
                "sheet_names": sheet_names_list,
            },
            source_format="xlsx",
            target_format="markdown",
        )
