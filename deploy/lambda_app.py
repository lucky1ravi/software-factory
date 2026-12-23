"""Where Lambda starts. The app sits in `src`, as it does in the repository."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from factory.web.cloud import handler  # noqa: E402

__all__ = ["handler"]
