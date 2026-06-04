# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""Utility functions for file processing and text manipulation."""

import os
import re
import time
from typing import List, Optional, Tuple


def get_file_extension(filepath: str) -> str:
    """Extract lowercase file extension without dot."""
    _, ext = os.path.splitext(filepath)
    return ext.lower().lstrip(".")


def get_file_size(filepath: str) -> int:
    """Get file size in bytes."""
    return os.path.getsize(filepath)


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def sanitize_filename(filename: str, max_length: int = 200) -> str:
    """Sanitize a filename for safe file system usage."""
    # Replace problematic characters
    filename = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', filename)
    # Remove leading/trailing whitespace and dots
    filename = filename.strip(". ")
    # Truncate if too long
    if len(filename) > max_length:
        name, ext = os.path.splitext(filename)
        filename = name[:max_length - len(ext)] + ext
    return filename or "unnamed"


def ensure_output_dir(output_dir: str) -> None:
    """Ensure output directory exists."""
    os.makedirs(output_dir, exist_ok=True)


def generate_output_path(
    input_path: str,
    output_dir: str,
    extension: str = ".md",
    preserve_name: bool = True,
) -> str:
    """Generate output file path."""
    if preserve_name:
        basename = os.path.splitext(os.path.basename(input_path))[0]
        basename = sanitize_filename(basename)
        return os.path.join(output_dir, basename + extension)
    else:
        return os.path.join(output_dir, extension.lstrip("."))


def read_file_safe(
    filepath: str,
    encoding: str = "utf-8",
    fallback_encoding: str = "latin-1",
) -> Tuple[str, str]:
    """
    Read file content with encoding fallback.

    Returns:
        Tuple of (content, actual_encoding_used)
    """
    for enc in [encoding, fallback_encoding]:
        try:
            with open(filepath, "r", encoding=enc) as f:
                return f.read(), enc
        except (UnicodeDecodeError, UnicodeError):
            continue
    # Last resort: read as bytes and decode with errors
    with open(filepath, "rb") as f:
        return f.read().decode(fallback_encoding, errors="replace"), fallback_encoding


def escape_markdown(text: str) -> str:
    """Escape special Markdown characters in text."""
    # Characters that have special meaning in Markdown
    special_chars = r"\\`*_{}[]()#+-.!|>"
    result = []
    for char in text:
        if char in special_chars:
            result.append(f"\\{char}")
        else:
            result.append(char)
    return "".join(result)


def unescape_markdown(text: str) -> str:
    """Remove Markdown escaping."""
    return re.sub(r"\\([\\`*_{}\[\]()#+\-.!|>])", r"\1", text)


def truncate_text(text: str, max_length: int = 1000, suffix: str = "...") -> str:
    """Truncate text to max length with suffix."""
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def count_words(text: str) -> int:
    """Count words in text (handles CJK characters)."""
    # Count CJK characters individually
    cjk_count = len(re.findall(r"[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff]", text))
    # Count non-CJK words
    non_cjk_text = re.sub(r"[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff]", " ", text)
    word_count = len(non_cjk_text.split())
    return cjk_count + word_count


class Timer:
    """Simple context manager for timing operations."""

    def __init__(self):
        self.start_time = 0.0
        self.end_time = 0.0
        self.elapsed_ms = 0.0

    def __enter__(self):
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, *args):
        self.end_time = time.perf_counter()
        self.elapsed_ms = (self.end_time - self.start_time) * 1000
