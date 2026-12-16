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

## Running OpenSearch locally

Requirements: Docker with the Compose plugin, and permission to talk to the Docker daemon.

```bash
./docker/start_opensearch.sh
```

OpenSearch is then available at http://localhost:9200

### Docker permissions (Linux)

If you get `permission denied while trying to connect to the docker API`, your user is not in the `docker` group.

```bash
sudo usermod -aG docker "$USER"
```

Then log out and back in (a new terminal is not enough), or run `newgrp docker` for the current shell.
