# from pathlib import Path

# import pytest

from goedl.cli import main


def test_no_command_returns_1() -> None:
    assert main([]) == 1
