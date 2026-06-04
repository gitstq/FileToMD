# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""JSON to Markdown converter."""

import json
import os
from typing import Any, List, Optional, Union

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
    ConverterInfo,
    ConversionPriority,
)
from filetomd.core.utils import read_file_safe


class JSONConverter(BaseConverter):
    """Convert JSON files to readable Markdown format."""

    def get_info(self) -> ConverterInfo:
        return ConverterInfo(
            name="json",
            description="JSON to Markdown converter with pretty formatting and structure analysis",
            supported_formats=["json", "jsonl"],
            output_format="markdown",
            priority=ConversionPriority.HIGH,
            version="1.0.0",
        )

    def _format_value(self, value: Any, indent: int = 0, max_depth: int = 10) -> str:
        """Format a JSON value as Markdown text."""
        prefix = "  " * indent
        indent_str = "  " * (indent + 1)

        if value is None:
            return f"{prefix}`null`"
        elif isinstance(value, bool):
            return f"{prefix}`{str(value).lower()}`"
        elif isinstance(value, (int, float)):
            return f"{prefix}`{value}`"
        elif isinstance(value, str):
            return f"{prefix}{value}"
        elif isinstance(value, list):
            if not value:
                return f"{prefix}`[]`"
            if indent >= max_depth:
                return f"{prefix}`[{len(value)} items]`"
            lines = [f"{prefix}- "]
            for item in value:
                if isinstance(item, dict):
                    lines.append(f"{indent_str}- ")
                    for k, v in item.items():
                        lines.append(f"{indent_str}  **{k}**: {self._format_value(v, 0, max_depth - indent - 1).strip()}")
                elif isinstance(item, list):
                    lines.append(f"{indent_str}- {self._format_value(item, 0, max_depth - indent - 1).strip()}")
                else:
                    lines.append(f"{indent_str}- {self._format_value(item, 0, max_depth - indent - 1).strip()}")
            return "\n".join(lines)
        elif isinstance(value, dict):
            if not value:
                return f"{prefix}`{{}}`"
            if indent >= max_depth:
                return f"{prefix}`{{{len(value)} keys}}`"
            lines = []
            for k, v in value.items():
                if isinstance(v, (dict, list)) and v:
                    lines.append(f"{prefix}**{k}**:")
                    lines.append(self._format_value(v, indent + 1, max_depth))
                else:
                    lines.append(f"{prefix}- **{k}**: {self._format_value(v, 0, max_depth - indent - 1).strip()}")
            return "\n".join(lines)
        else:
            return f"{prefix}{str(value)}"

    def _dict_to_table(self, data: dict, max_rows: int = 0) -> str:
        """Convert a flat dict to a Markdown table."""
        lines = ["| Key | Value |", "| --- | --- |"]
        for i, (k, v) in enumerate(data.items()):
            if max_rows > 0 and i >= max_rows:
                lines.append(f"| ... | *+{len(data) - max_rows} more* |")
                break
            val_str = str(v) if not isinstance(v, str) else v
            if len(val_str) > 200:
                val_str = val_str[:200] + "..."
            lines.append(f"| `{k}` | {val_str} |")
        return "\n".join(lines)

    def _list_of_dicts_to_table(self, data: list, max_rows: int = 0) -> str:
        """Convert a list of dicts to a Markdown table."""
        if not data:
            return "`[]`"

        # Collect all keys
        all_keys = []
        for item in data:
            if isinstance(item, dict):
                for k in item.keys():
                    if k not in all_keys:
                        all_keys.append(k)

        if not all_keys:
            return self._format_value(data)

        # Build table
        header = "| " + " | ".join(all_keys) + " |"
        separator = "| " + " | ".join(["---"] * len(all_keys)) + " |"
        lines = [header, separator]

        for i, item in enumerate(data):
            if max_rows > 0 and i >= max_rows:
                lines.append(f"| ... | *+{len(data) - max_rows} more rows* |")
                break
            row = []
            for key in all_keys:
                val = item.get(key, "") if isinstance(item, dict) else ""
                val_str = str(val) if not isinstance(val, str) else val
                if len(val_str) > 100:
                    val_str = val_str[:100] + "..."
                row.append(val_str.replace("|", "\\|").replace("\n", " "))
            lines.append("| " + " | ".join(row) + " |")

        return "\n".join(lines)

    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """Convert JSON file to Markdown."""
        config = kwargs.get("config")
        encoding = getattr(config, "encoding", "utf-8") if config else "utf-8"
        fallback = getattr(config, "encoding_fallback", "latin-1") if config else "latin-1"

        format_mode = kwargs.get("format_mode", "auto")  # auto, table, tree, code
        max_rows = kwargs.get("max_rows", 0)
        max_depth = kwargs.get("max_depth", 10)

        if isinstance(input_data, str):
            filepath = input_data
        else:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["JSONConverter requires a file path string"],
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

        # Handle JSONL format
        ext = os.path.splitext(filepath)[1].lower().lstrip(".")
        if ext == "jsonl":
            lines = content.strip().split("\n")
            json_objects = []
            parse_errors = []
            for i, line in enumerate(lines):
                line = line.strip()
                if line:
                    try:
                        json_objects.append(json.loads(line))
                    except json.JSONDecodeError:
                        parse_errors.append(f"Line {i + 1}: invalid JSON")

            if not json_objects:
                return ConversionResult(
                    status=ConversionStatus.FAILED,
                    errors=["No valid JSON objects found in JSONL file"] + parse_errors,
                )

            md_content = self._list_of_dicts_to_table(json_objects, max_rows)
            if parse_errors:
                md_content += f"\n\n> ⚠️ {len(parse_errors)} lines had parse errors\n"

            return ConversionResult(
                status=ConversionStatus.SUCCESS,
                content=md_content + "\n",
                metadata={
                    "object_count": len(json_objects),
                    "parse_errors": len(parse_errors),
                    "format": "jsonl",
                },
                source_format="jsonl",
                target_format="markdown",
            )

        # Handle regular JSON
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=[f"JSON parsing error: {str(e)}"],
            )

        # Auto-detect best format
        if format_mode == "auto":
            if isinstance(data, list) and data and isinstance(data[0], dict):
                format_mode = "table"
            elif isinstance(data, dict) and not any(
                isinstance(v, (dict, list)) for v in data.values()
            ):
                format_mode = "table"
            else:
                format_mode = "tree"

        # Format based on mode
        if format_mode == "code":
            try:
                pretty = json.dumps(data, indent=2, ensure_ascii=False)
                md_content = f"```json\n{pretty}\n```\n"
            except TypeError:
                md_content = f"```json\n{content}\n```\n"
        elif format_mode == "table":
            if isinstance(data, list):
                md_content = self._list_of_dicts_to_table(data, max_rows)
            elif isinstance(data, dict):
                md_content = self._dict_to_table(data, max_rows)
            else:
                md_content = f"`{json.dumps(data, ensure_ascii=False)}`\n"
        else:  # tree
            md_content = self._format_value(data, indent=0, max_depth=max_depth) + "\n"

        # Add metadata
        type_name = type(data).__name__
        if isinstance(data, list):
            type_name = f"array[{len(data)}]"
        elif isinstance(data, dict):
            type_name = f"object[{len(data)} keys]"

        header = f"<!-- JSON: {type_name}, encoding={actual_encoding} -->\n\n"

        return ConversionResult(
            status=ConversionStatus.SUCCESS,
            content=header + md_content,
            metadata={
                "type": type(data).__name__,
                "encoding": actual_encoding,
                "format_mode": format_mode,
            },
            source_format="json",
            target_format="markdown",
        )
