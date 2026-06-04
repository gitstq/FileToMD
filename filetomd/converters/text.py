# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""Plain text to Markdown converter."""

import os
from typing import Any, Optional

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
    ConverterInfo,
    ConversionPriority,
)
from filetomd.core.utils import read_file_safe


class TextConverter(BaseConverter):
    """Convert plain text files (.txt, .log, .cfg, .ini, .env, .sh, .bat, .ps1) to Markdown."""

    def get_info(self) -> ConverterInfo:
        return ConverterInfo(
            name="text",
            description="Plain text to Markdown converter with syntax detection",
            supported_formats=["txt", "log", "cfg", "ini", "env", "conf", "sh", "bash",
                               "bat", "ps1", "py", "js", "ts", "java", "c", "cpp", "h",
                               "hpp", "cs", "go", "rs", "rb", "php", "pl", "r", "sql",
                               "yaml", "yml", "toml", "properties", "makefile", "dockerfile"],
            output_format="markdown",
            priority=ConversionPriority.FALLBACK,
            version="1.0.0",
        )

    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """Convert plain text to Markdown code block."""
        config = kwargs.get("config")
        encoding = getattr(config, "encoding", "utf-8") if config else "utf-8"
        fallback = getattr(config, "encoding_fallback", "latin-1") if config else "latin-1"
        code_lang = kwargs.get("code_block_language", True)

        if isinstance(input_data, str):
            filepath = input_data
        else:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["TextConverter requires a file path string"],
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

        # Detect language from extension
        ext = os.path.splitext(filepath)[1].lower().lstrip(".")
        lang_map = {
            "py": "python", "js": "javascript", "ts": "typescript",
            "java": "java", "c": "c", "cpp": "cpp", "h": "c", "hpp": "cpp",
            "cs": "csharp", "go": "go", "rs": "rust", "rb": "ruby",
            "php": "php", "pl": "perl", "r": "r", "sql": "sql",
            "sh": "bash", "bash": "bash", "bat": "batch", "ps1": "powershell",
            "yaml": "yaml", "yml": "yaml", "toml": "toml",
            "dockerfile": "dockerfile", "makefile": "makefile",
            "cfg": "ini", "ini": "ini", "conf": "nginx",
            "env": "bash", "log": "text", "txt": "text",
            "properties": "properties",
        }
        lang = lang_map.get(ext, ext or "text")

        # Wrap in code block
        if code_lang:
            md_content = f"```{lang}\n{content}\n```\n"
        else:
            md_content = f"```\n{content}\n```\n"

        return ConversionResult(
            status=ConversionStatus.SUCCESS,
            content=md_content,
            metadata={
                "encoding": actual_encoding,
                "language": lang,
                "line_count": content.count("\n") + 1,
            },
            source_format=ext,
            target_format="markdown",
        )
