# FileToMD Test Suite

import os
import sys
import json
import csv
import io
import tempfile
import shutil

import pytest

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from filetomd import __version__
from filetomd.config import FileToMDConfig
from filetomd.core.engine import ConversionEngine
from filetomd.core.registry import ConverterRegistry
from filetomd.core.utils import (
    get_file_extension,
    sanitize_filename,
    format_file_size,
    escape_markdown,
    count_words,
    Timer,
)


class TestUtils:
    """Test utility functions."""

    def test_version(self):
        assert __version__ == "1.0.0"

    def test_get_file_extension(self):
        assert get_file_extension("test.txt") == "txt"
        assert get_file_extension("test.FILE") == "file"
        assert get_file_extension("noext") == ""
        assert get_file_extension(".hidden") == ""  # .hidden has no extension

    def test_sanitize_filename(self):
        assert sanitize_filename('test<>:"/\\|?*file') == "test_________file"
        assert sanitize_filename("  test  ") == "test"
        assert sanitize_filename(".hidden") == "hidden"

    def test_format_file_size(self):
        assert "B" in format_file_size(500)
        assert "KB" in format_file_size(2048)
        assert "MB" in format_file_size(1048576)

    def test_escape_markdown(self):
        result = escape_markdown("hello *world*")
        assert "\\*" in result

    def test_count_words(self):
        assert count_words("hello world") == 2
        assert count_words("你好世界") == 4  # CJK counted individually

    def test_timer(self):
        with Timer() as t:
            pass
        assert t.elapsed_ms >= 0


class TestConfig:
    """Test configuration management."""

    def test_default_config(self):
        config = FileToMDConfig()
        assert config.encoding == "utf-8"
        assert config.heading_style == "atx"

    def test_config_to_dict(self):
        config = FileToMDConfig()
        d = config.to_dict()
        assert "encoding" in d
        assert "output_dir" in d

    def test_config_to_json(self):
        config = FileToMDConfig()
        j = config.to_json()
        data = json.loads(j)
        assert data["encoding"] == "utf-8"

    def test_config_from_dict(self):
        config = FileToMDConfig.from_dict({"encoding": "gbk"})
        assert config.encoding == "gbk"

    def test_config_save_load(self, tmp_path):
        config = FileToMDConfig()
        filepath = str(tmp_path / "config.json")
        config.save(filepath)
        loaded = FileToMDConfig.from_file(filepath)
        assert loaded.encoding == config.encoding


class TestTextConverter:
    """Test plain text converter."""

    def setup_method(self):
        self.engine = ConversionEngine()
        self.engine.register_builtin_converters()
        self.tmpdir = tempfile.mkdtemp()

    def teardown_method(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_txt_conversion(self):
        filepath = os.path.join(self.tmpdir, "test.txt")
        with open(filepath, "w") as f:
            f.write("Hello, World!\nLine 2\n")

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "Hello, World!" in result.content
        assert "```text" in result.content

    def test_python_conversion(self):
        filepath = os.path.join(self.tmpdir, "test.py")
        with open(filepath, "w") as f:
            f.write("print('hello')\n")

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "```python" in result.content

    def test_missing_file(self):
        result = self.engine.convert_file("/nonexistent/file.txt")
        assert result.status.value == "failed"


class TestCSVConverter:
    """Test CSV converter."""

    def setup_method(self):
        self.engine = ConversionEngine()
        self.engine.register_builtin_converters()
        self.tmpdir = tempfile.mkdtemp()

    def teardown_method(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_csv_to_table(self):
        filepath = os.path.join(self.tmpdir, "test.csv")
        with open(filepath, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Age", "City"])
            writer.writerow(["Alice", "30", "NYC"])
            writer.writerow(["Bob", "25", "LA"])

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "Name" in result.content
        assert "Alice" in result.content
        assert "NYC" in result.content
        assert "| --- |" in result.content

    def test_tsv_conversion(self):
        filepath = os.path.join(self.tmpdir, "test.tsv")
        with open(filepath, "w") as f:
            f.write("Col1\tCol2\nVal1\tVal2\n")

        result = self.engine.convert_file(filepath)
        assert result.is_success

    def test_empty_csv(self):
        filepath = os.path.join(self.tmpdir, "empty.csv")
        with open(filepath, "w") as f:
            f.write("")

        result = self.engine.convert_file(filepath)
        assert result.is_success


class TestJSONConverter:
    """Test JSON converter."""

    def setup_method(self):
        self.engine = ConversionEngine()
        self.engine.register_builtin_converters()
        self.tmpdir = tempfile.mkdtemp()

    def teardown_method(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_json_object_to_table(self):
        filepath = os.path.join(self.tmpdir, "test.json")
        data = {"name": "Alice", "age": 30, "city": "NYC"}
        with open(filepath, "w") as f:
            json.dump(data, f)

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "Alice" in result.content

    def test_json_array_to_table(self):
        filepath = os.path.join(self.tmpdir, "test.json")
        data = [
            {"name": "Alice", "age": 30},
            {"name": "Bob", "age": 25},
        ]
        with open(filepath, "w") as f:
            json.dump(data, f)

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "| name | age |" in result.content

    def test_json_nested_tree(self):
        filepath = os.path.join(self.tmpdir, "nested.json")
        data = {"a": {"b": {"c": "deep"}}}
        with open(filepath, "w") as f:
            json.dump(data, f)

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "deep" in result.content

    def test_json_code_mode(self):
        filepath = os.path.join(self.tmpdir, "test.json")
        with open(filepath, "w") as f:
            json.dump({"key": "value"}, f)

        result = self.engine.convert_file(filepath, format_mode="code")
        assert result.is_success
        assert "```json" in result.content

    def test_invalid_json(self):
        filepath = os.path.join(self.tmpdir, "bad.json")
        with open(filepath, "w") as f:
            f.write("{invalid json}")

        result = self.engine.convert_file(filepath)
        assert not result.is_success


class TestXMLConverter:
    """Test XML converter."""

    def setup_method(self):
        self.engine = ConversionEngine()
        self.engine.register_builtin_converters()
        self.tmpdir = tempfile.mkdtemp()

    def teardown_method(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_xml_conversion(self):
        filepath = os.path.join(self.tmpdir, "test.xml")
        with open(filepath, "w") as f:
            f.write('<?xml version="1.0"?>\n<root><item>Hello</item></root>')

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "Hello" in result.content

    def test_xml_code_mode(self):
        filepath = os.path.join(self.tmpdir, "test.xml")
        with open(filepath, "w") as f:
            f.write("<root><item>test</item></root>")

        result = self.engine.convert_file(filepath, format_mode="code")
        assert result.is_success
        assert "```xml" in result.content


class TestHTMLConverter:
    """Test HTML converter."""

    def setup_method(self):
        self.engine = ConversionEngine()
        self.engine.register_builtin_converters()
        self.tmpdir = tempfile.mkdtemp()

    def teardown_method(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_html_basic(self):
        filepath = os.path.join(self.tmpdir, "test.html")
        with open(filepath, "w") as f:
            f.write("<html><body><h1>Title</h1><p>Hello World</p></body></html>")

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "# Title" in result.content
        assert "Hello World" in result.content

    def test_html_links(self):
        filepath = os.path.join(self.tmpdir, "links.html")
        with open(filepath, "w") as f:
            f.write('<html><body><a href="https://example.com">Example</a></body></html>')

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "[Example](https://example.com)" in result.content

    def test_html_table(self):
        filepath = os.path.join(self.tmpdir, "table.html")
        with open(filepath, "w") as f:
            f.write("""
<html><body><table>
<tr><th>Name</th><th>Age</th></tr>
<tr><td>Alice</td><td>30</td></tr>
</table></body></html>
""")

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "| Name | Age |" in result.content

    def test_html_list(self):
        filepath = os.path.join(self.tmpdir, "list.html")
        with open(filepath, "w") as f:
            f.write("<html><body><ul><li>Item 1</li><li>Item 2</li></ul></body></html>")

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "- Item 1" in result.content

    def test_html_formatting(self):
        filepath = os.path.join(self.tmpdir, "format.html")
        with open(filepath, "w") as f:
            f.write("<html><body><p><strong>bold</strong> and <em>italic</em></p></body></html>")

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "**bold**" in result.content
        assert "*italic*" in result.content


class TestMarkdownConverter:
    """Test Markdown processor."""

    def setup_method(self):
        self.engine = ConversionEngine()
        self.engine.register_builtin_converters()
        self.tmpdir = tempfile.mkdtemp()

    def teardown_method(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_md_normalize(self):
        filepath = os.path.join(self.tmpdir, "test.md")
        with open(filepath, "w") as f:
            f.write("Hello\r\nWorld\r\n\r\n\r\n")

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "Hello\nWorld" in result.content

    def test_md_preserve_content(self):
        filepath = os.path.join(self.tmpdir, "test.md")
        content = "# Title\n\nSome **bold** text.\n"
        with open(filepath, "w") as f:
            f.write(content)

        result = self.engine.convert_file(filepath)
        assert result.is_success
        assert "# Title" in result.content
        assert "**bold**" in result.content


class TestBatchConversion:
    """Test batch directory conversion."""

    def setup_method(self):
        self.engine = ConversionEngine()
        self.engine.register_builtin_converters()
        self.tmpdir = tempfile.mkdtemp()
        self.outdir = os.path.join(self.tmpdir, "output")
        os.makedirs(self.outdir, exist_ok=True)

    def teardown_method(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_batch_convert(self):
        # Create test files
        with open(os.path.join(self.tmpdir, "a.csv"), "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Col1", "Col2"])
            writer.writerow(["v1", "v2"])

        with open(os.path.join(self.tmpdir, "b.json"), "w") as f:
            json.dump({"key": "value"}, f)

        results = self.engine.convert_directory(self.tmpdir, output_dir=self.outdir)
        assert len(results) == 2

        success_count = sum(1 for r in results if r.is_success)
        assert success_count == 2

    def test_conversion_summary(self):
        with open(os.path.join(self.tmpdir, "test.csv"), "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["A", "B"])
            writer.writerow(["1", "2"])

        self.engine.convert_directory(self.tmpdir, output_dir=self.outdir)
        summary = self.engine.get_conversion_summary()
        assert summary["total_files"] == 1
        assert summary["successful"] == 1


class TestRegistry:
    """Test converter registry."""

    def test_registry_operations(self):
        registry = ConverterRegistry()
        assert registry.converter_count == 0

        from filetomd.converters.text import TextConverter
        registry.register(TextConverter())
        assert registry.converter_count == 1

        converter = registry.get_converter("text")
        assert converter is not None

        assert registry.is_format_supported("txt")
        assert not registry.is_format_supported("nonexistent")

    def test_unregister(self):
        registry = ConverterRegistry()
        from filetomd.converters.text import TextConverter
        registry.register(TextConverter())
        assert registry.unregister("text")
        assert registry.converter_count == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
