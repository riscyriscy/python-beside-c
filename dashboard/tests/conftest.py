from pathlib import Path

import pytest

from .samples import write_history, write_reports


@pytest.fixture
def reports(tmp_path: Path) -> Path:
    """A reports directory as the pipeline leaves it, with all tests passing."""
    write_reports(tmp_path)
    return tmp_path


@pytest.fixture
def history(tmp_path: Path) -> list[Path]:
    """Six report folders, two of them failed: one on a test and one on the coverage gate."""
    return write_history(tmp_path / "history")
