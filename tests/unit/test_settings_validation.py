import pytest
from pydantic import ValidationError

from diee.config.settings import Settings


def test_api_prefix_rejects_root_only_path() -> None:
    with pytest.raises(ValidationError, match="versioned path"):
        Settings(api_prefix="/")
