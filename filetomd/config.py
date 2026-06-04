# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""Configuration management for FileToMD."""

import json
import os
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any


@dataclass
class FileToMDConfig:
    """Global configuration for FileToMD conversion engine."""

    # Output settings
    output_dir: str = "./output"
    output_extension: str = ".md"
    overwrite: bool = False
    preserve_filename: bool = True

    # Markdown formatting
    heading_style: str = "atx"  # "atx" (# style) or "setext" (=== style)
    table_style: str = "pipe"  # "pipe" (| col |) or "grid" (+---+)
    code_block_language: bool = True  # Add language hints to code blocks
    max_line_length: int = 0  # 0 = no wrapping
    front_matter: bool = False  # Add YAML front matter with metadata

    # Processing settings
    batch_size: int = 100  # Files per batch in batch mode
    max_file_size_mb: int = 100  # Max file size in MB
    recursive: bool = False  # Recurse into subdirectories
    follow_symlinks: bool = False  # Follow symbolic links
    encoding: str = "utf-8"  # Default encoding for text files
    encoding_fallback: str = "latin-1"  # Fallback encoding

    # Plugin settings
    plugin_dirs: List[str] = field(default_factory=lambda: ["./plugins"])
    auto_discover_plugins: bool = True

    # Logging
    verbose: bool = False
    quiet: bool = False
    log_file: Optional[str] = None

    # Image handling
    extract_images: bool = False
    image_output_dir: str = "./output/images"
    image_base64: bool = False  # Embed images as base64

    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        """Convert config to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FileToMDConfig":
        """Create config from dictionary."""
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)

    @classmethod
    def from_json(cls, json_str: str) -> "FileToMDConfig":
        """Create config from JSON string."""
        return cls.from_dict(json.loads(json_str))

    @classmethod
    def from_file(cls, filepath: str) -> "FileToMDConfig":
        """Load config from JSON file."""
        with open(filepath, "r", encoding="utf-8") as f:
            return cls.from_json(f.read())

    def save(self, filepath: str) -> None:
        """Save config to JSON file."""
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(self.to_json())
