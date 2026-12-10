import os
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    api_key: str
    data_lake: Path


def config_path() -> Path:
    override = os.environ.get("GOEDL_CONFIG")
    if override:
        return Path(override)
    return Path.home() / ".config" / "goedl" / "config.toml"


def load_config(path: Path | None = None) -> Config:
    path = path or config_path()
    try:
        with path.open("rb") as f:
            raw = tomllib.load(f)
    except FileNotFoundError:
        raise RuntimeError(f"Config file not found: {path}") from None
    try:
        return Config(api_key=str(raw["api_key"]), data_lake=Path(raw["data_lake"]))
    except KeyError as e:
        raise RuntimeError(f"Missing key in {path}: {e.args[0]}") from None
