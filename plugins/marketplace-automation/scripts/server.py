"""Keep mutable research outside the installed plugin and reuse the shared seller lock."""
import os
from pathlib import Path

os.environ.setdefault("MARKETPLACE_ROOT", str(Path.home() / ".codex" / "marketplace-automation" / "state"))
os.environ.setdefault("PYTHONUTF8", "1")

from marketplace_lister.server import main

if __name__ == "__main__":
    main()
