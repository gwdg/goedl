# GOEDL

Göttinger Data Lake v2

## Development

### Python development (recommended)

**Requirements:**
- Git
- [uv](https://docs.astral.sh/uv/)

Set up the development environment:

```bash
uv sync --locked
```

This creates a virtual environment in `.venv/`, installs GOEDL in editable mode, and installs the development dependencies.

Run GOEDL:

```bash
uv run goedl --help
```

### Run CI checks

```bash
./scripts/ci.sh
```

This runs:
- Ruff linting
- Ruff formatting checks
- Mypy type checking
- Pytest

### Run mock CLI examples

```bash
./scripts/mock-cli.sh
```

The current CLI implementation uses mock data for demonstration and development.

---

## Building Python distributions (optional)

Build a wheel and source distribution:

```bash
uv build
```

The resulting packages are placed in `dist/`.
