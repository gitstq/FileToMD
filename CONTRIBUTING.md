# Contributing to FileToMD

Thank you for your interest in contributing to FileToMD! 🎉

## 🚀 Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/FileToMD.git`
3. Install development dependencies: `pip install -e ".[dev]"`
4. Run tests: `python -m pytest tests/ -v`

## 📋 Development Guidelines

### Code Style
- Follow PEP 8 conventions
- Use type hints for all function signatures
- Add docstrings to all public classes and methods
- Keep functions focused and small (< 50 lines)

### Commit Messages
Follow the Angular commit convention:
- `feat: add new converter for XYZ format`
- `fix: resolve CSV parsing issue with empty cells`
- `docs: update README with new usage examples`
- `refactor: simplify converter registry logic`
- `test: add unit tests for HTML converter`

### Creating a New Converter

1. Create a new file in `filetomd/converters/`
2. Extend `BaseConverter` class
3. Implement `get_info()` and `convert()` methods
4. Add unit tests in `tests/test_filetomd.py`
5. Register in `ConversionEngine.register_builtin_converters()`

Example:
```python
from filetomd.core.base import BaseConverter, ConversionResult, ConversionStatus, ConverterInfo

class MyConverter(BaseConverter):
    def get_info(self):
        return ConverterInfo(
            name="myformat",
            description="My custom format converter",
            supported_formats=["myf"],
        )

    def convert(self, input_data, **kwargs):
        # Your conversion logic here
        return ConversionResult(status=ConversionStatus.SUCCESS, content="...")
```

## 🐛 Reporting Issues

When reporting bugs, please include:
- FileToMD version
- Python version
- Input file format and size
- Expected vs actual behavior
- Minimal reproducible example

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.
