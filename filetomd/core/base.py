# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""Base classes and interfaces for file converters."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, BinaryIO, TextIO


class ConversionPriority(Enum):
    """Priority levels for converter selection."""
    HIGH = 1
    NORMAL = 5
    LOW = 10
    FALLBACK = 20


class ConversionStatus(Enum):
    """Status of a conversion operation."""
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"
    SKIPPED = "skipped"
    UNSUPPORTED = "unsupported"


@dataclass
class ConversionResult:
    """Result of a file conversion operation."""

    status: ConversionStatus
    content: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    source_format: str = ""
    target_format: str = "markdown"
    processing_time_ms: float = 0.0
    output_path: str = ""

    @property
    def is_success(self) -> bool:
        return self.status == ConversionStatus.SUCCESS

    @property
    def has_warnings(self) -> bool:
        return len(self.warnings) > 0

    @property
    def has_errors(self) -> bool:
        return len(self.errors) > 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "content_length": len(self.content),
            "metadata": self.metadata,
            "warnings": self.warnings,
            "errors": self.errors,
            "source_format": self.source_format,
            "target_format": self.target_format,
            "processing_time_ms": self.processing_time_ms,
            "output_path": self.output_path,
        }


@dataclass
class ConverterInfo:
    """Metadata about a converter."""

    name: str
    description: str
    supported_formats: List[str]
    output_format: str = "markdown"
    priority: ConversionPriority = ConversionPriority.NORMAL
    optional_dependencies: List[str] = field(default_factory=list)
    is_available: bool = True
    version: str = "1.0.0"

    def supports_format(self, fmt: str) -> bool:
        """Check if this converter supports a given format."""
        return fmt.lower() in [f.lower() for f in self.supported_formats]


class BaseConverter(ABC):
    """Abstract base class for all file converters."""

    @abstractmethod
    def get_info(self) -> ConverterInfo:
        """Return metadata about this converter."""
        pass

    @abstractmethod
    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """
        Convert input data to Markdown.

        Args:
            input_data: File path (str), file object, or raw content
            **kwargs: Additional conversion options

        Returns:
            ConversionResult with the converted content
        """
        pass

    def convert_file(self, filepath: str, **kwargs) -> ConversionResult:
        """Convenience method to convert a file by path."""
        return self.convert(filepath, **kwargs)

    def convert_stream(self, stream: BinaryIO, **kwargs) -> ConversionResult:
        """Convenience method to convert from a file stream."""
        return self.convert(stream, **kwargs)

    def is_available(self) -> bool:
        """Check if all required dependencies are available."""
        return True

    def validate_input(self, filepath: str) -> bool:
        """Validate if the input file can be processed."""
        return True

    def get_file_extensions(self) -> List[str]:
        """Get supported file extensions."""
        return self.get_info().supported_formats
