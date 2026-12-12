from pathlib import Path

import pytest

from goedl.cli import main
from goedl.config import load_config


def test_no_command_returns_1() -> None:
    assert False
    #assert main([]) == 1


def test_load_config(tmp_path: Path) -> None:
    cfg = tmp_path / "config.toml"
    cfg.write_text('api_key = "secret"\ndata_lake = "/data/lake"\n')
    config = load_config(cfg)
    assert config.api_key == "secret"
    assert config.data_lake == Path("/data/lake")


def test_load_config_missing(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError):
        load_config(tmp_path / "nope.toml")
