# FileToMD - Lightweight File to Markdown Converter
# Copyright (c) 2024. Licensed under MIT License.

"""HTML to Markdown converter - zero dependency implementation using stdlib html.parser."""

import os
import re
from html.parser import HTMLParser
from typing import Any, List, Optional, Tuple
from urllib.parse import urlparse

from filetomd.core.base import (
    BaseConverter,
    ConversionResult,
    ConversionStatus,
    ConverterInfo,
    ConversionPriority,
)
from filetomd.core.utils import read_file_safe


class _HTMLToMarkdownParser(HTMLParser):
    """HTML parser that converts HTML to Markdown."""

    # Block-level elements
    BLOCK_ELEMENTS = {
        "p", "div", "h1", "h2", "h3", "h4", "h5", "h6",
        "ul", "ol", "li", "blockquote", "pre", "code",
        "table", "tr", "td", "th", "thead", "tbody",
        "section", "article", "header", "footer", "nav",
        "main", "aside", "figure", "figcaption", "hr", "br",
        "dl", "dt", "dd", "details", "summary",
    }

    # Void elements (self-closing)
    VOID_ELEMENTS = {
        "br", "hr", "img", "input", "meta", "link",
        "area", "base", "col", "embed", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__()
        self.result: List[str] = []
        self.current_line: str = ""
        self.list_stack: List[Tuple[str, int]] = []  # (type, counter)
        self.in_pre: bool = False
        self.in_code: bool = False
        self.in_table: bool = False
        self.table_rows: List[List[str]] = []
        self.current_row: List[str] = []
        self.current_cell: str = ""
        self.in_head: bool = False
        self.in_style: bool = False
        self.in_script: bool = False
        self.link_href: str = ""
        self.link_text: str = ""
        self.heading_level: int = 0
        self.ignore_content: bool = False

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]):
        tag = tag.lower()
        attr_dict = dict(attrs)

        # Skip script and style content
        if tag in ("script", "style"):
            if tag == "script":
                self.in_script = True
            else:
                self.in_style = True
            self.ignore_content = True
            return

        if tag == "br":
            self._flush_line()
            self.result.append("")
            return

        if tag == "hr":
            self._flush_line()
            self.result.append("---")
            self.result.append("")
            return

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._flush_line()
            self.heading_level = int(tag[1])

        elif tag == "p":
            self._flush_line()

        elif tag == "blockquote":
            self._flush_line()

        elif tag == "pre":
            self._flush_line()
            self.in_pre = True

        elif tag == "code" and not self.in_pre:
            self.current_line += "`"

        elif tag == "strong" or tag == "b":
            self.current_line += "**"

        elif tag == "em" or tag == "i":
            self.current_line += "*"

        elif tag == "del" or tag == "s" or tag == "strike":
            self.current_line += "~~"

        elif tag == "a":
            self.link_href = attr_dict.get("href", "")
            self.link_text = ""

        elif tag == "img":
            alt = attr_dict.get("alt", "")
            src = attr_dict.get("src", "")
            title = attr_dict.get("title", "")
            if title:
                self.current_line += f'![{alt}]({src} "{title}")'
            else:
                self.current_line += f"![{alt}]({src})"

        elif tag == "ul":
            self._flush_line()
            self.list_stack.append(("ul", 0))

        elif tag == "ol":
            self._flush_line()
            self.list_stack.append(("ol", 0))

        elif tag == "li":
            self._flush_line()
            if self.list_stack:
                list_type, counter = self.list_stack[-1]
                indent = "  " * (len(self.list_stack) - 1)
                if list_type == "ul":
                    self.current_line = f"{indent}- "
                else:
                    self.list_stack[-1] = ("ol", counter + 1)
                    self.current_line = f"{indent}{counter + 1}. "

        elif tag == "table":
            self.in_table = True
            self.table_rows = []

        elif tag == "thead":
            self.in_head = True

        elif tag in ("tr",):
            self.current_row = []

        elif tag in ("td", "th"):
            self.current_cell = ""

        elif tag == "details":
            self._flush_line()

        elif tag == "summary":
            self._flush_line()

    def handle_endtag(self, tag: str):
        tag = tag.lower()

        if tag in ("script", "style"):
            self.in_script = False
            self.in_style = False
            self.ignore_content = False
            return

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._flush_line()
            if self.result:
                last = self.result[-1]
                prefix = "#" * self.heading_level + " "
                self.result[-1] = prefix + last
            self.heading_level = 0
            self.result.append("")

        elif tag == "p":
            self._flush_line()
            self.result.append("")

        elif tag == "blockquote":
            self._flush_line()
            # Indent all lines since last blank
            for i in range(len(self.result) - 1, -1, -1):
                if self.result[i] == "":
                    break
                self.result[i] = "> " + self.result[i]
            self.result.append("")

        elif tag == "pre":
            self._flush_line()
            if self.result:
                # Wrap collected pre content in code block
                code_lines = []
                for i in range(len(self.result) - 1, -1, -1):
                    if self.result[i].startswith("```"):
                        break
                    code_lines.insert(0, self.result.pop())
                if code_lines:
                    self.result.append("```")
                    self.result.extend(code_lines)
                    self.result.append("```")
            self.result.append("")
            self.in_pre = False

        elif tag == "code" and not self.in_pre:
            self.current_line += "`"

        elif tag in ("strong", "b"):
            self.current_line += "**"

        elif tag in ("em", "i"):
            self.current_line += "*"

        elif tag in ("del", "s", "strike"):
            self.current_line += "~~"

        elif tag == "a":
            text = self.link_text or self.current_line
            if self.link_href:
                self.current_line = f"[{text}]({self.link_href})"
            self.link_href = ""
            self.link_text = ""

        elif tag == "li":
            self._flush_line()

        elif tag in ("ul", "ol"):
            if self.list_stack:
                self.list_stack.pop()
            self.result.append("")

        elif tag == "thead":
            self.in_head = False

        elif tag in ("td", "th"):
            self.current_row.append(self.current_cell.strip())
            self.current_cell = ""

        elif tag == "tr":
            if self.current_row:
                self.table_rows.append(self.current_row)
            self.current_row = []

        elif tag == "table":
            self.in_table = False
            if self.table_rows:
                table_md = self._format_table()
                self.result.append(table_md)
                self.result.append("")

        elif tag == "details":
            self._flush_line()

        elif tag == "summary":
            self._flush_line()

    def handle_data(self, data: str):
        if self.ignore_content:
            return

        if self.in_table:
            self.current_cell += data
        elif self.link_href:
            self.link_text += data
        else:
            # Collapse whitespace
            text = re.sub(r"\s+", " ", data)
            self.current_line += text

    def handle_entityref(self, name: str):
        entities = {
            "amp": "&", "lt": "<", "gt": ">",
            "quot": '"', "apos": "'",
            "nbsp": " ", "mdash": "—", "ndash": "–",
            "laquo": "«", "raquo": "»",
            "copy": "©", "reg": "®", "trade": "™",
        }
        char = entities.get(name, f"&{name};")
        if not self.ignore_content:
            self.current_line += char

    def handle_charref(self, name: str):
        try:
            if name.startswith("x"):
                char = chr(int(name[1:], 16))
            else:
                char = chr(int(name))
            if not self.ignore_content:
                self.current_line += char
        except (ValueError, OverflowError):
            pass

    def _flush_line(self):
        if self.current_line.strip():
            self.result.append(self.current_line.strip())
        self.current_line = ""

    def _format_table(self) -> str:
        """Format collected table rows as Markdown table."""
        if not self.table_rows:
            return ""

        # Normalize column count
        max_cols = max(len(row) for row in self.table_rows)
        rows = []
        for row in self.table_rows:
            while len(row) < max_cols:
                row.append("")
            rows.append(row)

        lines = []
        for i, row in enumerate(rows):
            escaped = [cell.replace("|", "\\|").replace("\n", " ") for cell in row]
            line = "| " + " | ".join(escaped) + " |"
            lines.append(line)
            if i == 0:
                sep = "| " + " | ".join(["---"] * max_cols) + " |"
                lines.append(sep)

        return "\n".join(lines)

    def get_markdown(self) -> str:
        self._flush_line()
        return "\n".join(self.result)


class HTMLConverter(BaseConverter):
    """Convert HTML files to Markdown using stdlib html.parser (zero dependencies)."""

    def get_info(self) -> ConverterInfo:
        return ConverterInfo(
            name="html",
            description="HTML to Markdown converter - zero dependency using stdlib html.parser",
            supported_formats=["html", "htm", "xhtml"],
            output_format="markdown",
            priority=ConversionPriority.HIGH,
            version="1.0.0",
        )

    def convert(self, input_data: Any, **kwargs) -> ConversionResult:
        """Convert HTML file to Markdown."""
        config = kwargs.get("config")
        encoding = getattr(config, "encoding", "utf-8") if config else "utf-8"
        fallback = getattr(config, "encoding_fallback", "latin-1") if config else "latin-1"

        if isinstance(input_data, str):
            filepath = input_data
        else:
            return ConversionResult(
                status=ConversionStatus.FAILED,
                errors=["HTMLConverter requires a file path string"],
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

        # Remove DOCTYPE and html/head tags
        content = re.sub(r"<!DOCTYPE[^>]*>", "", content, flags=re.IGNORECASE)

        # Extract title if present
        title_match = re.search(r"<title[^>]*>(.*?)</title>", content, re.IGNORECASE | re.DOTALL)
        title = title_match.group(1).strip() if title_match else ""

        # Parse HTML to Markdown
        parser = _HTMLToMarkdownParser()
        try:
            parser.feed(content)
        except Exception as e:
            return ConversionResult(
                status=ConversionStatus.PARTIAL,
                content=f"<!-- HTML parsing error: {str(e)} -->\n\n```html\n{content[:5000]}\n```\n",
                warnings=[f"HTML parsing error: {str(e)}. Partial output."],
                source_format="html",
                target_format="markdown",
            )

        md_content = parser.get_markdown()

        # Clean up excessive blank lines
        md_content = re.sub(r"\n{3,}", "\n\n", md_content)
        md_content = md_content.strip() + "\n"

        # Add title heading if found
        if title and not md_content.startswith("#"):
            md_content = f"# {title}\n\n{md_content}"

        return ConversionResult(
            status=ConversionStatus.SUCCESS,
            content=md_content,
            metadata={
                "encoding": actual_encoding,
                "title": title,
                "char_count": len(md_content),
                "line_count": md_content.count("\n") + 1,
            },
            source_format="html",
            target_format="markdown",
        )
