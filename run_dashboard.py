#!/usr/bin/env python3
"""Run the SSEA dashboard."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ssea.dashboard.app import app
from ssea.config import get_settings


def main() -> None:
    settings = get_settings()
    app.run(host="0.0.0.0", port=settings.dashboard_port, debug=True)


if __name__ == "__main__":
    main()
