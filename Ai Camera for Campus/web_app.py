from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

# Ensure ai_cctv_system directory is in Python module search path
SYS_DIR = Path(__file__).resolve().parent / "ai_cctv_system"
if str(SYS_DIR) not in sys.path:
    sys.path.insert(0, str(SYS_DIR))

# Explicitly load ai_cctv_system/web_app.py to prevent self-import collision
target_file = SYS_DIR / "web_app.py"
spec = importlib.util.spec_from_file_location("ai_cctv_system_app", target_file)
cctv_module = importlib.util.module_from_spec(spec)
sys.modules["ai_cctv_system_app"] = cctv_module
spec.loader.exec_module(cctv_module)

app = cctv_module.app
database = cctv_module.database

if __name__ == "__main__":
    database.init_db()
    print("[INFO] Starting Campus Gate CCTV Web Dashboard at http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
