#!/usr/bin/env python3
"""Initialize database and seed demo data."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ssea.database.db_init import init_db
from ssea.database.seed_test_data import seed


def main() -> None:
    init_db()
    ids = seed()
    print("SSEA initialized.")
    print(ids)


if __name__ == "__main__":
    main()
