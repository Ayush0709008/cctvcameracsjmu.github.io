from __future__ import annotations

import sys
from pathlib import Path

# Ensure ai_cctv_system package directory is in Python module search path
SYS_DIR = Path(__file__).resolve().parent / "ai_cctv_system"
if str(SYS_DIR) not in sys.path:
    sys.path.insert(0, str(SYS_DIR))

from gui_app import main

if __name__ == "__main__":
    main()
