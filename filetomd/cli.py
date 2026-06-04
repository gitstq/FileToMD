#!/usr/bin/env python3
# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""
FileToMD CLI - Command-line interface for file-to-Markdown conversion.

Usage:
    filetomd convert <input> [options]
    filetomd batch <input_dir> [options]
    filetomd list-formats
    filetomd info
    filetomd init-config
"""

import argparse
import os
import sys
import json
import time

from filetomd import __version__
from filetomd.config import FileToMDConfig
from filetomd.core.engine import ConversionEngine


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="filetomd",
        description="FileToMD - Lightweight File-to-Markdown Conversion Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  filetomd convert document.pdf -o output.md
  filetomd convert data.csv --format-mode table
  filetomd convert report.html -o report.md
  filetomd batch ./docs -o ./markdown-output -r
  filetomd list-formats
  filetomd init-config > filetomd.json
        """,
    )

    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Convert command
    convert_parser = subparsers.add_parser(
        "convert",
        help="Convert a single file to Markdown",
        description="Convert a single file to Markdown format",
    )
    convert_parser.add_argument("input", help="Input file path")
    convert_parser.add_argument("-o", "--output", help="Output file path")
    convert_parser.add_argument("--format-mode", choices=["auto", "table", "tree", "code"],
                                default="auto", help="Output format mode (default: auto)")
    convert_parser.add_argument("--encoding", default="utf-8", help="Input file encoding")
    convert_parser.add_argument("--max-rows", type=int, default=0, help="Max rows for tables")
    convert_parser.add_argument("--max-cols", type=int, default=0, help="Max columns for tables")
    convert_parser.add_argument("--max-depth", type=int, default=10, help="Max nesting depth")
    convert_parser.add_argument("--no-code-lang", action="store_true", help="Disable code block language hints")
    convert_parser.add_argument("--overwrite", action="store_true", help="Overwrite existing output files")

    # Batch command
    batch_parser = subparsers.add_parser(
        "batch",
        help="Convert all files in a directory",
        description="Batch convert all supported files in a directory to Markdown",
    )
    batch_parser.add_argument("input_dir", help="Input directory path")
    batch_parser.add_argument("-o", "--output", help="Output directory path")
    batch_parser.add_argument("-r", "--recursive", action="store_true", help="Recurse into subdirectories")
    batch_parser.add_argument("--encoding", default="utf-8", help="Input file encoding")
    batch_parser.add_argument("--overwrite", action="store_true", help="Overwrite existing output files")

    # List formats command
    subparsers.add_parser(
        "list-formats",
        help="List all supported file formats",
    )

    # Info command
    subparsers.add_parser(
        "info",
        help="Show FileToMD version and configuration info",
    )

    # Init config command
    subparsers.add_parser(
        "init-config",
        help="Generate a default configuration file",
    )

    return parser


def cmd_convert(args) -> int:
    """Execute convert command."""
    engine = ConversionEngine()
    engine.register_builtin_converters()

    config = engine.config
    config.encoding = args.encoding
    config.overwrite = args.overwrite

    kwargs = {
        "format_mode": args.format_mode,
        "max_rows": args.max_rows,
        "max_cols": args.max_cols,
        "max_depth": args.max_depth,
        "code_block_language": not args.no_code_lang,
    }

    result = engine.convert_file(args.input, output_path=args.output, **kwargs)

    if result.is_success:
        if args.output or result.output_path:
            print(f"✅ Converted: {args.input} -> {result.output_path or args.output}")
        else:
            print(result.content)
        if result.has_warnings:
            for w in result.warnings:
                print(f"⚠️  Warning: {w}")
        return 0
    else:
        print(f"❌ Conversion failed: {args.input}")
        for err in result.errors:
            print(f"   Error: {err}")
        return 1


def cmd_batch(args) -> int:
    """Execute batch conversion command."""
    engine = ConversionEngine()
    engine.register_builtin_converters()

    config = engine.config
    config.encoding = args.encoding
    config.overwrite = args.overwrite
    config.recursive = args.recursive

    results = engine.convert_directory(
        args.input_dir,
        output_dir=args.output,
        recursive=args.recursive,
    )

    summary = engine.get_conversion_summary()
    total = summary["total_files"]
    success = summary["successful"]
    failed = summary["failed"]

    print(f"\n📊 Batch Conversion Summary")
    print(f"   Total: {total} | ✅ Success: {success} | ❌ Failed: {failed}")
    print(f"   Time: {summary['total_processing_time_ms']:.0f}ms")

    if failed > 0:
        print(f"\n❌ Failed conversions:")
        for r in results:
            if not r.is_success:
                for err in r.errors:
                    print(f"   - {err}")

    return 0 if failed == 0 else 1


def cmd_list_formats(args) -> int:
    """List all supported formats."""
    engine = ConversionEngine()
    engine.register_builtin_converters()

    formats = engine.get_supported_formats()

    print(f"\n📋 FileToMD Supported Formats (v{__version__})\n")
    print(f"{'Format':<12} {'Converter(s)':<30}")
    print("-" * 42)

    for fmt, converters in sorted(formats.items()):
        print(f".{fmt:<11} {', '.join(converters)}")

    print(f"\n📦 Total: {len(formats)} formats, {engine.registry.converter_count} converters")
    print(f"\n💡 Optional dependencies for extended format support:")
    print(f"   pip install python-docx  # DOCX support")
    print(f"   pip install openpyxl     # XLSX support")
    print(f"   pip install PyMuPDF      # PDF support")

    return 0


def cmd_info(args) -> int:
    """Show version and configuration info."""
    print(f"\n🦞 FileToMD - Lightweight File-to-Markdown Conversion Engine")
    print(f"   Version: {__version__}")
    print(f"   Python: {sys.version.split()[0]}")

    engine = ConversionEngine()
    engine.register_builtin_converters()

    print(f"   Converters: {engine.registry.converter_count}")
    print(f"   Formats: {len(engine.get_supported_formats())}")

    # Check optional dependencies
    optional_deps = {
        "python-docx": "DOCX",
        "openpyxl": "XLSX",
        "PyMuPDF": "PDF",
    }
    print(f"\n📦 Optional dependencies:")
    for pkg, fmt in optional_deps.items():
        try:
            __import__(pkg.replace("-", "_") if pkg != "PyMuPDF" else "fitz")
            print(f"   ✅ {pkg} ({fmt} support)")
        except ImportError:
            print(f"   ❌ {pkg} ({fmt} support) - not installed")

    return 0


def cmd_init_config(args) -> int:
    """Generate default configuration."""
    config = FileToMDConfig()
    print(config.to_json())
    return 0


def main() -> int:
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 0

    commands = {
        "convert": cmd_convert,
        "batch": cmd_batch,
        "list-formats": cmd_list_formats,
        "info": cmd_info,
        "init-config": cmd_init_config,
    }

    cmd_func = commands.get(args.command)
    if cmd_func:
        return cmd_func(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
