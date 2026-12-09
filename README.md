# goedl
Göttinger Data Lake v2

## Development

### Python installation (recommended)

**Requirements:**
- Git
- Python 3.11 or newer

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd goedl
```

Build and install GOEDL with its development dependencies:

```bash
./scripts/build-python.sh
```

This creates a virtual environment in `.venv` and installs GOEDL in editable mode.

Run GOEDL:

```bash
./.venv/bin/goedl --help
```

Alternatively, activate the virtual environment:

```bash
source .venv/bin/activate
goedl --help
```

### Run CI checks

```bash
./scripts/ci-python.sh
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

## Nix installation (alternative)

**Requirements:**
- Nix with Flakes support

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd goedl
```

Build GOEDL:

```bash
./scripts/build-nix.sh
```

Run the executable:

```bash
./result/bin/goedl --help
```

### Run CI checks

```bash
./scripts/ci-nix.sh
```

### Enter the development environment

```bash
nix --extra-experimental-features 'nix-command flakes' develop
```

### Run mock CLI examples

```bash
./scripts/mock-cli.sh
```
