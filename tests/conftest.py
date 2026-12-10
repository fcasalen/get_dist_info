from pathlib import Path

import pytest


@pytest.fixture
def mocks_folder():
    return Path(__file__).parent / "mocks"
