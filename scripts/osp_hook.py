#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Thin shim for the runtime hook dispatcher (kept for this repo's dev hooks).

The real implementation lives in ``server/hooks.py`` and is invoked as
``osp hook``. This shim only adds the repository root to ``sys.path`` so old
hooks that still call ``scripts/osp_hook.py`` keep working from any cwd.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from server.hooks import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
