# reqfmt

<p align="left">
  <img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License" />
  <img src="https://img.shields.io/badge/status-stable-green" alt="Status" />
</p>

A lightweight CLI tool that formats `requirements.txt` files with consistent package casing, whitespace, extras formatting, and alphabetical sorting. It also removes duplicates and optionally strips inline comments.

## About

`reqfmt` is useful for Python projects with hand-edited or merged `requirements.txt` files. It normalizes casing, collapses messy extras spacing, sorts requirements alphabetically, and removes duplicates. It’s designed as a small, focused alternative to heavier dependency formatters.

## Features

- Lowercases package names for consistency.
- Normalizes extras spacing: `pkg[extra1,extra2]` instead of `pkg[ extra1 , extra2 ]`.
- Deduplicates requirements, keeping the first occurrence.
- Sorts requirements alphabetically by package name.
- Strips leading/trailing and consecutive blank lines.
- Preserves comments, options lines (`-r`, `-i`, `-f`), and free-form lines.
- Supports `--check`, `--diff`, `--no-sort`, `--drop-comments`, and `-o` flags.

## Installation

```bash
git clone https://github.com/ethical-dilkhush/reqfmt.git
cd reqfmt
python -m pip install -e ".[dev]"
```

## Usage

```bash
# Format in place
reqfmt requirements.txt

# Diff without modifying
reqfmt requirements.txt --diff

# Check exit status
reqfmt requirements.txt --check

# Write to another file
reqfmt requirements.txt -o requirements-formatted.txt
```

### Options

| Flag | Description |
|---|---|
| `path` | Input file path. Default: `requirements.txt` |
| `--no-sort` | Do not sort requirements |
| `--drop-comments` | Strip inline comments |
| `--diff` | Print a diff instead of overwriting |
| `--check` | Exit 1 if the file would be reformatted |
| `-o`, `--output` | Write output to this path |

## Project Structure

```
reqfmt/
├── README.md
├── pyproject.toml
├── reqfmt.py
├── docs/
├── tests/
│   └── test_reqfmt.py
└── .gitignore
```

## Tags / Keywords

`requirements.txt`, `pip`, `format`, `cli`, `devtools`, `python`

## License

MIT
