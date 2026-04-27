import sys
from pathlib import Path

# In Docker: src/ is copied to /app/, tests live at /app/tests/.
# Locally: src/ is at repo_root/src/, tests at repo_root/tests/.
# This handles both cases by trying both paths.
_tests_dir = Path(__file__).resolve().parent
_repo_root = _tests_dir.parent

_src_dir = _repo_root / "src"
if _src_dir.is_dir():
    sys.path.insert(0, str(_src_dir))
else:
    sys.path.insert(0, str(_repo_root))
