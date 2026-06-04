<div align="center">

# 🦞 FileToMD

**Lightweight File-to-Markdown Conversion Engine**

[简体中文](#简体中文) | [繁體中文](#繁體中文) | [English](#english) | [日本語](#日本語)

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Formats](https://img.shields.io/badge/Formats-54+-orange.svg)](#supported-formats)
[![Zero Deps](https://img.shields.io/badge/Core-Zero%20Dependencies-brightgreen.svg)](#installation)

*Convert any file to clean Markdown — the lightweight way.*

</div>

---

<a id="简体中文"></a>

## 🇨🇳 简体中文

### 🎉 项目介绍

**FileToMD** 是一个轻量级、插件化的文件转Markdown转换引擎。它的核心设计理念是**零依赖核心**——仅使用Python标准库即可运行，同时通过可选依赖和插件系统支持DOCX、XLSX、PDF等复杂格式的转换。

#### 💡 灵感来源

在AI时代，Markdown已成为大语言模型（LLM）消费内容的首选格式。然而，日常工作中我们大量使用PDF、Word、Excel、HTML、CSV、JSON等格式，将这些文件转换为高质量的Markdown一直是一个痛点。FileToMD正是为解决这一问题而生。

#### 🌟 自研差异化亮点

- **零依赖核心**：核心功能仅使用Python标准库，无需安装任何第三方包即可运行
- **插件化架构**：通过注册表模式管理转换器，用户可轻松扩展自定义格式
- **智能格式检测**：自动识别文件类型，选择最优转换策略
- **批量处理**：支持递归目录批量转换，保持目录结构
- **多输出模式**：表格模式、树形模式、代码块模式自由切换
- **编码兼容**：自动检测文件编码，支持UTF-8/Latin-1等主流编码

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📄 **54+格式支持** | TXT、CSV、JSON、XML、HTML、Markdown、DOCX、XLSX、PDF等 |
| ⚡ **零依赖核心** | 核心转换器仅使用Python标准库 |
| 🔌 **插件系统** | 支持自定义转换器插件 |
| 📁 **批量转换** | 递归目录批量处理 |
| 🎯 **智能输出** | 自动选择最佳Markdown输出格式 |
| 🌍 **编码兼容** | 自动检测和回退编码 |
| 📊 **转换统计** | 详细的转换结果报告 |
| ⚙️ **灵活配置** | JSON配置文件支持 |

### 🚀 快速开始

#### 环境要求

- Python 3.9 或更高版本
- pip（Python包管理器）

#### 安装

```bash
# 基础安装（零依赖，支持TXT/CSV/JSON/XML/HTML/MD）
pip install filetomd

# 安装DOCX支持
pip install filetomd[docx]

# 安装XLSX支持
pip install filetomd[xlsx]

# 安装PDF支持
pip install filetomd[pdf]

# 安装所有可选支持
pip install filetomd[all]
```

#### 从源码安装

```bash
git clone https://github.com/gitstq/FileToMD.git
cd FileToMD
pip install -e .
```

#### 基本使用

```bash
# 转换单个文件
filetomd convert document.pdf -o output.md

# 转换CSV为表格
filetomd convert data.csv --format-mode table

# 转换JSON（代码块模式）
filetomd convert config.json --format-mode code

# 转换HTML文件
filetomd convert page.html -o page.md

# 批量转换目录
filetomd batch ./docs -o ./markdown-output -r

# 查看支持的格式
filetomd list-formats

# 查看版本和配置信息
filetomd info

# 生成默认配置文件
filetomd init-config > filetomd.json
```

#### Python API使用

```python
from filetomd import ConversionEngine, FileToMDConfig

# 创建引擎
engine = ConversionEngine()
engine.register_builtin_converters()

# 转换单个文件
result = engine.convert_file("data.csv")
print(result.content)

# 批量转换目录
results = engine.convert_directory("./docs", output_dir="./output", recursive=True)

# 查看转换统计
summary = engine.get_conversion_summary()
print(f"成功: {summary['successful']}/{summary['total_files']}")
```

### 📖 详细使用指南

#### 支持的格式

| 分类 | 格式 | 依赖 |
|------|------|------|
| 📝 文本 | TXT, LOG, CFG, INI, SH, BAT, PY, JS, TS等 | 无 |
| 📊 数据 | CSV, TSV, JSON, JSONL, XML | 无 |
| 🌐 网页 | HTML, HTM, XHTML | 无 |
| 📄 文档 | Markdown, MDX, RST | 无 |
| 📑 Office | DOCX, DOC | python-docx |
| 📈 表格 | XLSX, XLS | openpyxl |
| 📕 PDF | PDF | PyMuPDF |

#### 输出格式模式

```bash
# 自动模式（默认）- 根据内容智能选择
filetomd convert data.json --format-mode auto

# 表格模式 - 将数据转为Markdown表格
filetomd convert data.json --format-mode table

# 树形模式 - 展示嵌套结构
filetomd convert data.json --format-mode tree

# 代码块模式 - 原始格式代码块
filetomd convert data.json --format-mode code
```

#### 配置文件

创建 `filetomd.json` 配置文件：

```json
{
  "output_dir": "./markdown-output",
  "heading_style": "atx",
  "table_style": "pipe",
  "encoding": "utf-8",
  "max_file_size_mb": 100,
  "recursive": false,
  "verbose": false
}
```

### 💡 设计思路与迭代规划

#### 设计理念

FileToMD遵循"**核心最小化，能力可扩展**"的设计哲学：
- 核心引擎仅依赖Python标准库，确保在任何Python环境中都能运行
- 通过可选依赖和插件系统，按需扩展格式支持
- 转换器注册表模式，使得添加新格式转换器就像搭积木一样简单

#### 后续规划

- [ ] 🖼️ 图片提取与Base64嵌入支持
- [ ] 📊 Pandas DataFrame直接转换
- [ ] 🔄 Markdown反向转换（MD→DOCX/HTML）
- [ ] 🌐 在线Web转换服务
- [ ] 📱 REST API服务端
- [ ] 🔍 OCR集成（Tesseract/PaddleOCR）

### 📦 打包与部署

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
python -m pytest tests/ -v

# 构建分发包
python -m build

# 发布到PyPI
twine upload dist/*
```

### 🤝 贡献指南

欢迎贡献！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feat/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feat/amazing-feature`)
5. 发起Pull Request

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

<a id="繁體中文"></a>

## 🇹🇼 繁體中文

### 🎉 專案介紹

**FileToMD** 是一個輕量級、插件化的檔案轉Markdown轉換引擎。核心設計理念是**零依賴核心**——僅使用Python標準庫即可運行，同時透過可選依賴和插件系統支援DOCX、XLSX、PDF等複雜格式的轉換。

#### 💡 靈感來源

在AI時代，Markdown已成為大語言模型（LLM）消費內容的首選格式。然而，日常工作中我們大量使用PDF、Word、Excel、HTML、CSV、JSON等格式，將這些檔案轉換為高品質的Markdown一直是一個痛點。FileToMD正是為解決這一問題而生。

#### 🌟 自研差異化亮點

- **零依賴核心**：核心功能僅使用Python標準庫，無需安裝任何第三方套件即可運行
- **插件化架構**：透過註冊表模式管理轉換器，使用者可輕鬆擴展自訂格式
- **智慧格式偵測**：自動識別檔案類型，選擇最佳轉換策略
- **批次處理**：支援遞迴目錄批次轉換，保持目錄結構
- **多輸出模式**：表格模式、樹形模式、程式碼區塊模式自由切換
- **編碼相容**：自動偵測檔案編碼，支援UTF-8/Latin-1等主流編碼

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📄 **54+格式支援** | TXT、CSV、JSON、XML、HTML、Markdown、DOCX、XLSX、PDF等 |
| ⚡ **零依賴核心** | 核心轉換器僅使用Python標準庫 |
| 🔌 **插件系統** | 支援自訂轉換器插件 |
| 📁 **批次轉換** | 遞迴目錄批次處理 |
| 🎯 **智慧輸出** | 自動選擇最佳Markdown輸出格式 |
| 🌍 **編碼相容** | 自動偵測和回退編碼 |
| 📊 **轉換統計** | 詳細的轉換結果報告 |
| ⚙️ **靈活配置** | JSON配置檔案支援 |

### 🚀 快速開始

#### 環境要求

- Python 3.9 或更高版本
- pip（Python套件管理器）

#### 安裝

```bash
# 基礎安裝（零依賴，支援TXT/CSV/JSON/XML/HTML/MD）
pip install filetomd

# 安裝DOCX支援
pip install filetomd[docx]

# 安裝XLSX支援
pip install filetomd[xlsx]

# 安裝PDF支援
pip install filetomd[pdf]

# 安裝所有可選支援
pip install filetomd[all]
```

#### 從原始碼安裝

```bash
git clone https://github.com/gitstq/FileToMD.git
cd FileToMD
pip install -e .
```

#### 基本使用

```bash
# 轉換單一檔案
filetomd convert document.pdf -o output.md

# 轉換CSV為表格
filetomd convert data.csv --format-mode table

# 轉換JSON（程式碼區塊模式）
filetomd convert config.json --format-mode code

# 轉換HTML檔案
filetomd convert page.html -o page.md

# 批次轉換目錄
filetomd batch ./docs -o ./markdown-output -r

# 查看支援的格式
filetomd list-formats

# 查看版本和配置資訊
filetomd info

# 產生預設配置檔案
filetomd init-config > filetomd.json
```

#### Python API使用

```python
from filetomd import ConversionEngine, FileToMDConfig

# 建立引擎
engine = ConversionEngine()
engine.register_builtin_converters()

# 轉換單一檔案
result = engine.convert_file("data.csv")
print(result.content)

# 批次轉換目錄
results = engine.convert_directory("./docs", output_dir="./output", recursive=True)

# 查看轉換統計
summary = engine.get_conversion_summary()
print(f"成功: {summary['successful']}/{summary['total_files']}")
```

### 📖 詳細使用指南

#### 支援的格式

| 分類 | 格式 | 依賴 |
|------|------|------|
| 📝 文字 | TXT, LOG, CFG, INI, SH, BAT, PY, JS, TS等 | 無 |
| 📊 資料 | CSV, TSV, JSON, JSONL, XML | 無 |
| 🌐 網頁 | HTML, HTM, XHTML | 無 |
| 📄 文件 | Markdown, MDX, RST | 無 |
| 📑 Office | DOCX, DOC | python-docx |
| 📈 表格 | XLSX, XLS | openpyxl |
| 📕 PDF | PDF | PyMuPDF |

### 💡 設計思路與迭代規劃

#### 設計理念

FileToMD遵循「**核心最小化，能力可擴展**」的設計哲學：
- 核心引擎僅依賴Python標準庫，確保在任何Python環境中都能運行
- 透過可選依賴和插件系統，按需擴展格式支援
- 轉換器註冊表模式，使得新增格式轉換器就像搭積木一樣簡單

#### 後續規劃

- [ ] 🖼️ 圖片擷取與Base64嵌入支援
- [ ] 📊 Pandas DataFrame直接轉換
- [ ] 🔄 Markdown反向轉換（MD→DOCX/HTML）
- [ ] 🌐 線上Web轉換服務
- [ ] 📱 REST API服務端
- [ ] 🔍 OCR整合（Tesseract/PaddleOCR）

### 🤝 貢獻指南

歡迎貢獻！請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<a id="english"></a>

## 🇺🇸 English

### 🎉 Introduction

**FileToMD** is a lightweight, plugin-based file-to-Markdown conversion engine. Its core design philosophy is **zero-dependency core** — it runs using only the Python standard library, while supporting complex formats like DOCX, XLSX, and PDF through optional dependencies and a plugin system.

#### 💡 Inspiration

In the AI era, Markdown has become the preferred format for Large Language Models (LLMs) to consume content. However, we work daily with PDF, Word, Excel, HTML, CSV, JSON, and many other formats. Converting these files to high-quality Markdown has always been a pain point. FileToMD was born to solve this problem.

#### 🌟 Differentiation Highlights

- **Zero-dependency core**: Core functionality uses only the Python standard library — no third-party packages needed
- **Plugin architecture**: Converter registry pattern allows easy extension with custom format converters
- **Smart format detection**: Automatically identifies file types and selects the optimal conversion strategy
- **Batch processing**: Recursive directory batch conversion with preserved directory structure
- **Multiple output modes**: Table mode, tree mode, and code block mode — switch freely
- **Encoding compatible**: Auto-detects file encoding with UTF-8/Latin-1 fallback support

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 📄 **54+ Format Support** | TXT, CSV, JSON, XML, HTML, Markdown, DOCX, XLSX, PDF, and more |
| ⚡ **Zero Core Dependencies** | Core converters use only the Python standard library |
| 🔌 **Plugin System** | Support for custom converter plugins |
| 📁 **Batch Conversion** | Recursive directory batch processing |
| 🎯 **Smart Output** | Auto-selects the best Markdown output format |
| 🌍 **Encoding Compatible** | Auto-detection and encoding fallback |
| 📊 **Conversion Stats** | Detailed conversion result reports |
| ⚙️ **Flexible Config** | JSON configuration file support |

### 🚀 Quick Start

#### Requirements

- Python 3.9 or higher
- pip (Python package manager)

#### Installation

```bash
# Basic install (zero dependencies, supports TXT/CSV/JSON/XML/HTML/MD)
pip install filetomd

# Install with DOCX support
pip install filetomd[docx]

# Install with XLSX support
pip install filetomd[xlsx]

# Install with PDF support
pip install filetomd[pdf]

# Install all optional support
pip install filetomd[all]
```

#### Install from Source

```bash
git clone https://github.com/gitstq/FileToMD.git
cd FileToMD
pip install -e .
```

#### Basic Usage

```bash
# Convert a single file
filetomd convert document.pdf -o output.md

# Convert CSV to table
filetomd convert data.csv --format-mode table

# Convert JSON (code block mode)
filetomd convert config.json --format-mode code

# Convert HTML file
filetomd convert page.html -o page.md

# Batch convert directory
filetomd batch ./docs -o ./markdown-output -r

# List supported formats
filetomd list-formats

# Show version and config info
filetomd info

# Generate default config file
filetomd init-config > filetomd.json
```

#### Python API

```python
from filetomd import ConversionEngine, FileToMDConfig

# Create engine
engine = ConversionEngine()
engine.register_builtin_converters()

# Convert a single file
result = engine.convert_file("data.csv")
print(result.content)

# Batch convert directory
results = engine.convert_directory("./docs", output_dir="./output", recursive=True)

# View conversion summary
summary = engine.get_conversion_summary()
print(f"Success: {summary['successful']}/{summary['total_files']}")
```

### 📖 Detailed Guide

#### Supported Formats

| Category | Formats | Dependencies |
|----------|---------|-------------|
| 📝 Text | TXT, LOG, CFG, INI, SH, BAT, PY, JS, TS, etc. | None |
| 📊 Data | CSV, TSV, JSON, JSONL, XML | None |
| 🌐 Web | HTML, HTM, XHTML | None |
| 📄 Docs | Markdown, MDX, RST | None |
| 📑 Office | DOCX, DOC | python-docx |
| 📈 Spreadsheets | XLSX, XLS | openpyxl |
| 📕 PDF | PDF | PyMuPDF |

#### Output Format Modes

```bash
# Auto mode (default) — intelligently selects based on content
filetomd convert data.json --format-mode auto

# Table mode — converts data to Markdown tables
filetomd convert data.json --format-mode table

# Tree mode — displays nested structure
filetomd convert data.json --format-mode tree

# Code block mode — raw format in code blocks
filetomd convert data.json --format-mode code
```

### 💡 Design Philosophy & Roadmap

#### Design Philosophy

FileToMD follows the "**minimal core, extensible capabilities**" philosophy:
- The core engine relies only on the Python standard library, ensuring it runs in any Python environment
- Optional dependencies and the plugin system enable on-demand format support
- The converter registry pattern makes adding new format converters as simple as building blocks

#### Roadmap

- [ ] 🖼️ Image extraction and Base64 embedding
- [ ] 📊 Pandas DataFrame direct conversion
- [ ] 🔄 Reverse Markdown conversion (MD→DOCX/HTML)
- [ ] 🌐 Online Web conversion service
- [ ] 📱 REST API server
- [ ] 🔍 OCR integration (Tesseract/PaddleOCR)

### 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<a id="日本語"></a>

## 🇯🇵 日本語

### 🎉 プロジェクト紹介

**FileToMD**は、軽量でプラグインベースのファイルからMarkdownへの変換エンジンです。コア設計理念は**ゼロ依存コア**——Python標準ライブラリのみで動作し、オプション依存とプラグインシステムでDOCX、XLSX、PDFなどの複雑なフォーマット変換をサポートします。

#### 💡 インスピレーション

AI時代において、Markdownは大規模言語モデル（LLM）がコンテンツを消費するための推奨フォーマットです。しかし、日常業務ではPDF、Word、Excel、HTML、CSV、JSONなど多様なフォーマットを使用しており、これらを高品質なMarkdownに変換することは常に課題でした。FileToMDはこの課題を解決するために生まれました。

#### 🌟 差別化ポイント

- **ゼロ依存コア**：コア機能はPython標準ライブラリのみを使用
- **プラグインアーキテクチャ**：レジストリパターンでコンバーターを管理
- **スマート形式検出**：ファイルタイプを自動識別し最適な変換戦略を選択
- **バッチ処理**：ディレクトリの再帰的バッチ変換
- **複数出力モード**：テーブルモード、ツリーモード、コードブロックモード
- **エンコーディング互換**：自動エンコーディング検出とフォールバック

### ✨ コア機能

| 機能 | 説明 |
|------|------|
| 📄 **54+形式サポート** | TXT、CSV、JSON、XML、HTML、Markdown、DOCX、XLSX、PDF等 |
| ⚡ **ゼロ依存コア** | Python標準ライブラリのみで動作 |
| 🔌 **プラグインシステム** | カスタムコンバータープラグイン対応 |
| 📁 **バッチ変換** | 再帰的ディレクトリバッチ処理 |
| 🎯 **スマート出力** | 最適なMarkdown出力形式を自動選択 |
| 🌍 **エンコーディング互換** | 自動検出とフォールバック対応 |

### 🚀 クイックスタート

#### インストール

```bash
# 基本インストール（ゼロ依存）
pip install filetomd

# 全オプションサポート
pip install filetomd[all]
```

#### 基本使用

```bash
# 単一ファイル変換
filetomd convert document.pdf -o output.md

# CSVをテーブルに変換
filetomd convert data.csv --format-mode table

# ディレクトリのバッチ変換
filetomd batch ./docs -o ./markdown-output -r

# サポート形式一覧
filetomd list-formats
```

### 🤝 コントリビューション

コントリビューション歓迎！[CONTRIBUTING.md](CONTRIBUTING.md)をご覧ください。

### 📄 ライセンス

[MIT License](LICENSE) の下で公開されています。

---

<div align="center">

**Made with ❤️ by [BlueEagle Team](https://github.com/gitstq)**

⭐ Star this repo if you find it useful!

</div>
